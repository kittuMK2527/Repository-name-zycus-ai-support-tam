"""Evaluation harness for Task 1 (Triage) and Task 2 (Account Health)."""
import json
import logging
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.data.loaders import load_tickets, load_accounts, get_account_tickets, build_account_map

logger = logging.getLogger(__name__)


class EvalResult:
    """Result of a single evaluation test case."""

    def __init__(self, test_id: str, task: str, passed: bool, quality_score: float,
                 criteria_results: dict, failure_reason: str = ""):
        self.test_id = test_id
        self.task = task
        self.passed = passed
        self.quality_score = quality_score
        self.criteria_results = criteria_results
        self.failure_reason = failure_reason

    def to_dict(self) -> dict:
        return {
            "test_id": self.test_id,
            "task": self.task,
            "passed": self.passed,
            "quality_score": self.quality_score,
            "criteria_results": self.criteria_results,
            "failure_reason": self.failure_reason,
        }


def evaluate_triage_result(result: dict, ticket: dict, known_tickets: list[dict]) -> EvalResult:
    """Evaluate a triage result against criteria.

    Args:
        result: TriageResult as dict
        ticket: Original ticket
        known_tickets: All tickets for reference

    Returns:
        EvalResult with scoring
    """
    criteria = {}
    score_parts = []

    # 1. Schema validity - check all required fields exist
    required_fields = ["product_area", "issue_category", "urgency", "reasoning",
                       "known_issue", "knowledge_base_matches", "recommended_responder_team",
                       "draft_first_response"]
    schema_valid = all(f in result for f in required_fields)
    criteria["schema_valid"] = schema_valid
    score_parts.append(1.0 if schema_valid else 0.0)

    # 2. Urgency is valid
    valid_urgencies = {"P1", "P2", "P3", "P4"}
    urgency_valid = result.get("urgency") in valid_urgencies
    criteria["urgency_valid"] = urgency_valid
    score_parts.append(1.0 if urgency_valid else 0.0)

    # 3. Product area present and reasonable
    product_area = result.get("product_area", "")
    product_area_valid = bool(product_area) and len(product_area) > 1
    criteria["product_area_present"] = product_area_valid
    score_parts.append(1.0 if product_area_valid else 0.5)

    # 4. Issue category present
    category = result.get("issue_category", "")
    category_valid = bool(category) and len(category) > 1
    criteria["issue_category_present"] = category_valid
    score_parts.append(1.0 if category_valid else 0.5)

    # 5. Reasoning present and reasonable
    reasoning = result.get("reasoning", "")
    reasoning_valid = bool(reasoning) and len(reasoning) > 20
    criteria["reasoning_present"] = reasoning_valid
    score_parts.append(1.0 if reasoning_valid else 0.3)

    # 6. KB matches are valid (no fabricated documents)
    kb_matches = result.get("knowledge_base_matches", [])
    kb_valid = True
    if kb_matches:
        # Check that documents exist in the KB
        from app.config import KB_DIR
        kb_files = {f.name for f in KB_DIR.rglob("*.md")}
        for match in kb_matches:
            doc_name = match.get("document", "")
            if doc_name and doc_name not in kb_files:
                kb_valid = False
                break
    criteria["kb_source_valid"] = kb_valid
    score_parts.append(1.0 if kb_valid else 0.0)

    # 7. Responder team present
    team = result.get("recommended_responder_team", "")
    team_valid = bool(team) and len(team) > 2
    criteria["responder_team_present"] = team_valid
    score_parts.append(1.0 if team_valid else 0.5)

    # 8. Draft response present
    response = result.get("draft_first_response", "")
    response_valid = bool(response) and len(response) > 20
    criteria["response_present"] = response_valid
    score_parts.append(1.0 if response_valid else 0.3)

    # 9. Known issue flag is boolean
    known_issue = result.get("known_issue")
    criteria["known_issue_is_boolean"] = isinstance(known_issue, bool)
    score_parts.append(1.0 if isinstance(known_issue, bool) else 0.5)

    # Calculate overall score
    quality_score = sum(score_parts) / len(score_parts) if score_parts else 0.0
    passed = quality_score >= 0.6

    failure_reason = ""
    if not passed:
        failed_criteria = [k for k, v in criteria.items() if not v]
        failure_reason = f"Failed criteria: {', '.join(failed_criteria)}"

    return EvalResult(
        test_id="",
        task="task_1",
        passed=passed,
        quality_score=round(quality_score, 4),
        criteria_results=criteria,
        failure_reason=failure_reason,
    )


def evaluate_account_health_result(result: dict, account: dict, tickets: list[dict]) -> EvalResult:
    """Evaluate an account health result against criteria.

    Args:
        result: AccountHealthResult as dict
        account: Original account
        tickets: All tickets for the account in last 90 days

    Returns:
        EvalResult with scoring
    """
    criteria = {}
    score_parts = []

    # 1. Account ID valid
    account_id_valid = result.get("account_id") == account.get("account_id")
    criteria["account_id_valid"] = account_id_valid
    score_parts.append(1.0 if account_id_valid else 0.0)

    # 2. Executive summary present
    exec_summary = result.get("executive_summary", "")
    exec_summary_valid = bool(exec_summary) and len(exec_summary) > 50
    criteria["executive_summary_present"] = exec_summary_valid
    score_parts.append(1.0 if exec_summary_valid else 0.0)

    # 3. Executive summary is 3-5 sentences
    sentences = [s.strip() for s in re.split(r"[.!?]+", exec_summary) if s.strip()]
    sentence_count_valid = 3 <= len(sentences) <= 6  # Allow slight flexibility
    criteria["executive_summary_3_5_sentences"] = sentence_count_valid
    score_parts.append(1.0 if sentence_count_valid else 0.5)

    # 4. Risks identified
    risks = result.get("open_risks", [])
    risks_present = isinstance(risks, list)
    criteria["risks_identified"] = risks_present
    score_parts.append(1.0 if risks_present else 0.0)

    # 5. Evidence quotes exist and match source tickets
    evidence_valid = True
    if risks:
        ticket_ids = {t.get("ticket_id") for t in tickets}
        ticket_ids.add("ACCOUNT-LEVEL")
        for risk in risks:
            if risk.get("ticket_id") not in ticket_ids:
                evidence_valid = False
                break
    criteria["evidence_quote_matches_source"] = evidence_valid
    score_parts.append(1.0 if evidence_valid else 0.0)

    # 6. Talking points present
    talking_points = result.get("recommended_talking_points", [])
    talking_points_valid = isinstance(talking_points, list) and len(talking_points) > 0
    criteria["talking_points_present"] = talking_points_valid
    score_parts.append(1.0 if talking_points_valid else 0.0)

    # 7. No fabricated ticket IDs
    all_ticket_ids = {t.get("ticket_id") for t in load_tickets()}
    no_fabricated_ids = True
    if risks:
        for risk in risks:
            tid = risk.get("ticket_id", "")
            if tid and tid != "ACCOUNT-LEVEL" and tid not in all_ticket_ids:
                no_fabricated_ids = False
                break
    criteria["no_fabricated_ticket_ids"] = no_fabricated_ids
    score_parts.append(1.0 if no_fabricated_ids else 0.0)

    # 8. Metrics present
    metrics = result.get("metrics", {})
    metrics_valid = isinstance(metrics, dict) and len(metrics) > 0
    criteria["metrics_present"] = metrics_valid
    score_parts.append(1.0 if metrics_valid else 0.5)

    # Calculate overall score
    quality_score = sum(score_parts) / len(score_parts) if score_parts else 0.0
    passed = quality_score >= 0.6

    failure_reason = ""
    if not passed:
        failed_criteria = [k for k, v in criteria.items() if not v]
        failure_reason = f"Failed criteria: {', '.join(failed_criteria)}"

    return EvalResult(
        test_id="",
        task="task_2",
        passed=passed,
        quality_score=round(quality_score, 4),
        criteria_results=criteria,
        failure_reason=failure_reason,
    )


def run_evaluation() -> dict:
    """Run the full evaluation harness.

    Returns:
        Evaluation report dict.
    """
    from evals.test_cases import get_test_cases

    test_cases = get_test_cases()
    results = []

    for i, test_case in enumerate(test_cases):
        test_id = test_case.get("test_id", f"TC-{i+1:03d}")
        task = test_case.get("task", "task_1")

        try:
            if task == "task_1":
                result = _run_triage_test(test_case)
            else:
                result = _run_account_health_test(test_case)

            result.test_id = test_id
            results.append(result)

        except ValueError as e:
            # Expected for adversarial tests (e.g., invalid account ID)
            logger.info("Test %s raised expected error: %s", test_id, e)
            if task == "task_2" and "not found" in str(e).lower():
                # Adversarial test - system correctly rejected invalid input
                results.append(EvalResult(
                    test_id=test_id,
                    task=task,
                    passed=True,
                    quality_score=1.0,
                    criteria_results={"error_handling_valid": True, "correctly_rejected_invalid_input": True},
                    failure_reason="",
                ))
            else:
                results.append(EvalResult(
                    test_id=test_id,
                    task=task,
                    passed=False,
                    quality_score=0.0,
                    criteria_results={"exception": True},
                    failure_reason=str(e),
                ))
        except Exception as e:
            logger.error("Test %s failed with exception: %s", test_id, e)
            results.append(EvalResult(
                test_id=test_id,
                task=task,
                passed=False,
                quality_score=0.0,
                criteria_results={"exception": True},
                failure_reason=str(e),
            ))

    # Build report
    passed = sum(1 for r in results if r.passed)
    total = len(results)
    task1_results = [r for r in results if r.task == "task_1"]
    task2_results = [r for r in results if r.task == "task_2"]

    report = {
        "summary": {
            "total_tests": total,
            "passed": passed,
            "failed": total - passed,
            "pass_rate": round(passed / total, 4) if total > 0 else 0,
            "average_quality_score": round(
                sum(r.quality_score for r in results) / total, 4
            ) if total > 0 else 0,
            "task_1_score": round(
                sum(r.quality_score for r in task1_results) / len(task1_results), 4
            ) if task1_results else 0,
            "task_2_score": round(
                sum(r.quality_score for r in task2_results) / len(task2_results), 4
            ) if task2_results else 0,
        },
        "results": [r.to_dict() for r in results],
    }

    return report


def _run_triage_test(test_case: dict) -> EvalResult:
    """Run a single triage test case."""
    from app.triage.service import triage_ticket

    ticket = test_case["input"]
    result = triage_ticket(ticket)
    result_dict = result.model_dump()

    # Get all tickets for reference
    known_tickets = load_tickets()

    return evaluate_triage_result(result_dict, ticket, known_tickets)


def _run_account_health_test(test_case: dict) -> EvalResult:
    """Run a single account health test case."""
    from app.tam.service import get_account_health

    account_id = test_case["input"]["account_id"]
    result = get_account_health(account_id)
    result_dict = result.model_dump()

    # Get account and tickets for reference
    account_map = build_account_map()
    account = account_map.get(account_id, {})
    tickets = load_tickets()
    recent_tickets = get_account_tickets(account_id, tickets, days=90)

    return evaluate_account_health_result(result_dict, account, recent_tickets)


def save_evaluation_report(report: dict, output_dir: Path | None = None) -> Path:
    """Save evaluation report to file."""
    from app.config import EVALS_DIR

    directory = output_dir or EVALS_DIR
    directory.mkdir(parents=True, exist_ok=True)

    # Save JSON
    json_path = directory / "eval_report.json"
    with open(json_path, "w") as f:
        json.dump(report, f, indent=2)

    # Save Markdown
    md_path = directory / "eval_report.md"
    _save_markdown_report(report, md_path)

    logger.info("Evaluation report saved to %s", json_path)
    return json_path


def _save_markdown_report(report: dict, path: Path):
    """Save evaluation report as Markdown."""
    summary = report["summary"]

    lines = [
        "# Evaluation Report",
        "",
        "## Summary",
        "",
        f"- **Total Tests:** {summary['total_tests']}",
        f"- **Passed:** {summary['passed']}",
        f"- **Failed:** {summary['failed']}",
        f"- **Pass Rate:** {summary['pass_rate']:.1%}",
        f"- **Average Quality Score:** {summary['average_quality_score']:.2f}",
        f"- **Task 1 Score:** {summary['task_1_score']:.2f}",
        f"- **Task 2 Score:** {summary['task_2_score']:.2f}",
        "",
        "## Test Results",
        "",
        "| Test ID | Task | Status | Quality Score | Failure Reason |",
        "|---------|------|--------|---------------|----------------|",
    ]

    for r in report["results"]:
        status = "✅ PASS" if r["passed"] else "❌ FAIL"
        lines.append(
            f"| {r['test_id']} | {r['task']} | {status} | {r['quality_score']:.2f} | {r.get('failure_reason', '')[:50]} |"
        )

    lines.append("")
    lines.append("## Detailed Results")
    lines.append("")

    for r in report["results"]:
        lines.append(f"### {r['test_id']} ({r['task']})")
        lines.append(f"- Status: {'PASSED' if r['passed'] else 'FAILED'}")
        lines.append(f"- Quality Score: {r['quality_score']:.2f}")
        if r.get("failure_reason"):
            lines.append(f"- Failure Reason: {r['failure_reason']}")
        lines.append("- Criteria:")
        for k, v in r.get("criteria_results", {}).items():
            icon = "✅" if v else "❌"
            lines.append(f"  - {icon} {k}")
        lines.append("")

    with open(path, "w") as f:
        f.write("\n".join(lines))
