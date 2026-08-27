"""FastAPI routes for the AI Support & TAM Intelligence Platform."""
import logging
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.triage.schemas import TriageRequest, TriageResult
from app.tam.schemas import AccountHealthRequest, AccountHealthResult
from app.evaluation.evaluator import run_evaluation, save_evaluation_report

logger = logging.getLogger(__name__)

app = FastAPI(
    title="AI Support & TAM Intelligence Platform",
    description="Internal AI platform for Technical Support and TAM teams",
    version="1.0.0",
)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "version": "1.0.0"}


@app.post("/api/v1/triage", response_model=TriageResult)
async def triage_ticket(request: TriageRequest):
    """Triage a support ticket.

    Accepts a ticket with subject and body, and returns structured triage analysis
    including product area, issue category, urgency, reasoning, KB matches,
    responder team recommendation, and draft first response.
    """
    try:
        from app.triage.service import triage_ticket as do_triage
        result = do_triage(request)
        return result
    except Exception as e:
        logger.error("Triage failed: %s", e)
        raise HTTPException(status_code=500, detail=f"Triage analysis failed: {str(e)}")


@app.post("/api/v1/account-health", response_model=AccountHealthResult)
async def account_health(request: AccountHealthRequest):
    """Generate account health analysis.

    Accepts an account ID and returns a comprehensive health brief including
    executive summary, open risks, and recommended talking points.
    """
    try:
        from app.tam.service import get_account_health
        result = get_account_health(request.account_id)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error("Account health analysis failed: %s", e)
        raise HTTPException(status_code=500, detail=f"Account health analysis failed: {str(e)}")


@app.get("/api/v1/evaluation")
async def run_eval():
    """Run the evaluation harness and return results."""
    try:
        report = run_evaluation()
        save_evaluation_report(report)
        return report
    except Exception as e:
        logger.error("Evaluation failed: %s", e)
        raise HTTPException(status_code=500, detail=f"Evaluation failed: {str(e)}")
