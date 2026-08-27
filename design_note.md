# Design Note — AI Support & TAM Intelligence Platform

## A. Failure Modes

### 1. Incorrect Ticket Classification

**Failure:** The system assigns wrong urgency (e.g., P4 for a production outage) or misclassifies the product area/issue category.

**Detection:** Rule-based urgency factors are logged with each classification. The evaluation harness checks that urgency values are valid (P1–P4) and that product area/category fields are populated. Discrepancies between the LLM's classification and rule-based signals are flagged in reasoning.

**Mitigation:** The system uses a dual-layer approach: rule-based extraction of urgency factors (production outage detection, affected user count, security keywords, escalation language) feeds into a deterministic priority classifier. The LLM provides supplementary reasoning but the core urgency assignment is grounded in extracted evidence. This reduces dependence on LLM judgment for critical priority decisions.

### 2. Hallucinated KB References

**Failure:** The LLM fabricates a knowledge base document, error code, or solution that does not exist in the provided documentation.

**Detection:** The evaluation harness validates that all KB document references in the output match actual filenames in the knowledge base directory. The retriever returns only chunks from indexed documents with explicit source filenames.

**Mitigation:** KB retrieval is decoupled from LLM generation. The retriever (TF-IDF based, deterministic) fetches relevant chunks and passes them as context to the LLM. The system prompt explicitly instructs the model to use only provided KB content and to state "no relevant KB found" when evidence is insufficient. Retrieved chunks include source filenames for traceability.

### 3. Incorrect Churn Risk Detection

**Failure:** The system flags normal support interactions as churn risk, or misses genuine churn signals, leading to false alarms or missed retention opportunities.

**Detection:** Each risk item includes the specific evidence quote from the source ticket or account data. The evaluation harness verifies that evidence quotes originate from actual tickets and that ticket IDs are valid.

**Mitigation:** Risk detection uses pattern-matching on specific linguistic signals (competitor mentions, escalation language, recurring issue patterns) combined with account-level health indicators (NPS, usage trend, health status). The system distinguishes between evidence-backed risk, normal support issues, and uncertain signals. Each risk includes a direct evidence quote that can be verified against the source data.

## B. Latency vs Quality

### Decision Made: TF-IDF Retrieval Over Embedding-Based Search

I chose TF-IDF lexical search over embedding-based vector retrieval. This decision prioritizes determinism, zero external API dependency for retrieval, and acceptable relevance quality for the provided dataset.

**Effect on Quality:** TF-IDF captures exact keyword matches well (error codes, product names, module names) but may miss semantic similarity. For a support triage use case where tickets contain specific error messages and product references, lexical matching is often sufficient and sometimes superior to embedding-based retrieval.

**Effect on Latency:** TF-IDF retrieval is local and fast (~10ms for 500+ chunks). Embedding-based retrieval would add either a local model load (~2s cold start) or an external API call (~100-500ms per query).

**If latency became the hard constraint:** I would pre-compute TF-IDF vectors at document load time (already done) and implement caching for repeated queries. For embedding-based approaches, I would use a local sentence-transformers model with pre-computed embeddings stored in memory, avoiding external API calls entirely. The trade-off would be increased memory usage (~100MB for the embedding model) in exchange for better semantic retrieval quality.

## C. Data Sensitivity

The platform handles synthetic data, but the architecture is designed to handle real PII safely:

**Data Minimization:** The system processes only the fields needed for triage and health analysis. Ticket bodies and account summaries are passed to the LLM for analysis but are not stored beyond the request lifecycle. No raw ticket data is persisted in logs.

**Secrets Management:** API keys are stored exclusively in environment variables via `.env` files. The `.env` file is excluded from version control via `.gitignore`. A `.env.example` template is provided with placeholder values. No secrets are printed in logs or error messages.

**API Boundaries:** The LLM API key is used only for the configured LLM endpoint. No data is transmitted to external services beyond the LLM provider. The system does not perform web scraping or make unauthorized external calls.

**Logging Precautions:** Application logs include operation metadata (ticket IDs, account IDs, processing timestamps) but exclude ticket body content, customer names, or PII. Error messages are sanitized to prevent credential leakage.

**No Real Customer Data:** The entire system operates on synthetic mock data. All company names, contact details, and ticket content are fictional.

## D. Scaling — 10x Ticket Volume

### What Breaks First

**1. LLM API Throughput:** With 5,000 tickets requiring triage, sequential LLM calls become the bottleneck. At ~2s per call, processing all tickets would take ~2.8 hours.

**2. Retrieval Index Size:** TF-IDF IDF computation becomes expensive with very large document sets, though this is a one-time cost at startup.

**3. Memory:** Loading 5,000 tickets and their metadata in memory is manageable (~10MB), but the TF-IDF vectors for a much larger KB would grow linearly.

### Mitigation Strategy

**Batching and Async Processing:** Implement async LLM calls with `asyncio.gather()` and rate limiting. Process tickets in batches of 10-50, with exponential backoff on rate limits.

**Caching:** Cache triage results for duplicate or similar tickets. Use ticket content hashing to detect near-duplicates. Cache KB retrieval results for repeated product/area combinations.

**Pre-computed Risk Signals:** For account health, pre-compute risk scores at regular intervals (e.g., hourly) rather than computing on-demand. Store risk scores in a lightweight cache (Redis or in-memory).

**Embedding Pre-computation:** Switch from on-the-fly TF-IDF to pre-computed embeddings stored in a vector database (FAISS, Chroma) for O(log n) retrieval at scale.

**Queue-Based Processing:** Decouple ticket ingestion from triage processing using a message queue (e.g., Redis Streams, SQS). Tickets are enqueued immediately and processed asynchronously, providing instant acknowledgment to users.

**Horizontal Scaling:** The FastAPI application is stateless and can be horizontally scaled behind a load balancer. The retrieval index is read-only after initialization and can be shared across instances via shared memory or a pre-built index file.
