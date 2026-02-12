"""
Decision Finalization Node

TODO: Implement decision finalization node for preparing final documentation
- Create decision_finalization_node function accepting LoanApplicationState
- Clone the state for safe modification
- Extract decision from state (APPROVED, DENIED, CONDITIONAL_APPROVAL)
- For DENIED decisions: generate improvement_suggestions based on denial reasons
  - Credit score improvements if score < 670
  - Income improvements if verification status indicates concerns
  - DTI improvements if level is HIGH or CRITICAL
  - Collateral improvements if adequacy is INSUFFICIENT
  - General suggestions: reapply after 6-12 months, consider co-signer
- For CONDITIONAL_APPROVAL: ensure conditions list is populated
- Update state.updated_at with current timestamp
- Log decision finalization completion with decision and approved amount
- Handle errors and update state.error with error message
- Return updated state with finalized decision documentation
"""

from __future__ import annotations

import logging
from datetime import datetime, UTC
from typing import List

from state import LoanApplicationState

logger = logging.getLogger("node.decision_finalization")


def decision_finalization_node(state: LoanApplicationState) -> LoanApplicationState:
    """Finalize decision and ensure supporting documentation fields."""
    updated = state.clone()
    try:
        decision = updated.decision or _infer_decision(updated)
        updated.decision = decision

        if decision == "DENIED":
            updated.improvement_suggestions = _build_improvement_suggestions(updated)
        elif decision == "CONDITIONAL_APPROVAL" and not updated.conditions:
            updated.conditions = ["Provide additional documentation for final approval"]

        updated.updated_at = datetime.now(UTC).isoformat()
        logger.info(
            "Decision finalization complete: decision=%s approved=%.2f",
            updated.decision,
            updated.approved_amount or 0.0,
        )
        return updated
    except Exception as exc:
        updated.error = f"Decision finalization error: {exc}"
        logger.error(updated.error)
        return updated


def _infer_decision(state: LoanApplicationState) -> str:
    if state.overall_risk_score >= 8.0:
        return "APPROVED"
    if state.overall_risk_score >= 5.0:
        return "CONDITIONAL_APPROVAL"
    return "DENIED"


def _build_improvement_suggestions(state: LoanApplicationState) -> List[str]:
    suggestions = []
    credit_score = _extract_value(state.credit_results, "credit_score") or state.credit_score
    if credit_score and credit_score < 670:
        suggestions.append("Improve credit score by paying down balances and on-time payments")

    verification_status = _extract_value(state.income_results, "verification_status")
    if verification_status in {"INSUFFICIENT_INCOME", "EMPLOYMENT_CONCERN", "DOCUMENTATION_REQUIRED"}:
        suggestions.append("Strengthen income verification with complete documentation")

    dti_level = _extract_value(state.dti_results, "dti_level")
    if dti_level in {"HIGH", "CRITICAL"}:
        suggestions.append("Lower debt-to-income ratio by reducing existing debt")

    collateral_adequacy = _extract_value(state.collateral_results, "collateral_adequacy")
    if collateral_adequacy in {"INSUFFICIENT", "MISSING_REQUIRED"}:
        suggestions.append("Provide additional collateral or reduce loan amount")

    if not suggestions:
        suggestions.append("Reapply after 6-12 months with improved financial profile")
        suggestions.append("Consider a co-signer to strengthen the application")

    return suggestions


def _extract_value(results: List[dict], key: str):
    if not results:
        return None
    for result in results:
        if key in result:
            return result.get(key)
    return None
