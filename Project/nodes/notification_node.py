"""
Notification Node

TODO: Implement notification node for sending email notifications
- Create notification_node function accepting LoanApplicationState
- Clone the state for safe modification
- Check if applicant_email is provided, skip if not
- Initialize EmailService instance
- Format decision summary including:
  - Application ID, decision, risk score, confidence
  - Requested amount and purpose
  - Approved terms for APPROVED/CONDITIONAL_APPROVAL (amount, rate, term, payment)
  - Conditions list if applicable
  - Denial reasons and improvement suggestions for DENIED
  - Decision rationale from coordination_summary
- Call EmailService.send_loan_decision() with formatted summary
- Record notification in state.notifications_sent list with type, recipient, status, timestamp
- Log notification success or failure
- Set state.workflow_complete = True
- Update state.updated_at with current timestamp
- Handle errors and record error notification in state
- Return updated state with notification status
"""

from __future__ import annotations

import logging
from datetime import datetime
from typing import List

from services.email_service import EmailService
from state import LoanApplicationState

logger = logging.getLogger("node.notification")


def notification_node(state: LoanApplicationState) -> LoanApplicationState:
    """Send notification email and update workflow status."""
    updated = state.clone()
    try:
        if not updated.applicant_email:
            _record_notification(updated, "email", "skipped", "No applicant email provided")
            updated.workflow_complete = True
            updated.updated_at = datetime.utcnow().isoformat()
            logger.info("Notification skipped: missing applicant email")
            return updated

        email_service = EmailService()
        summary = _build_decision_summary(updated)
        sent = email_service.send_loan_decision(
            updated.applicant_email,
            updated.applicant_name or "Applicant",
            updated.application_id,
            updated.decision or "PENDING",
            updated.loan_amount or 0.0,
            summary,
        )

        _record_notification(
            updated,
            "email",
            "sent" if sent else "failed",
            summary if sent else "Email service not configured or send failed",
        )
        updated.workflow_complete = True
        updated.updated_at = datetime.utcnow().isoformat()
        logger.info("Notification status: %s", "sent" if sent else "failed")
        return updated
    except Exception as exc:
        updated.error = f"Notification error: {exc}"
        _record_notification(updated, "email", "error", updated.error)
        updated.workflow_complete = True
        updated.updated_at = datetime.utcnow().isoformat()
        logger.error(updated.error)
        return updated


def _build_decision_summary(state: LoanApplicationState) -> str:
    lines: List[str] = []
    lines.append(f"Application ID: {state.application_id}")
    lines.append(f"Decision: {state.decision}")
    lines.append(f"Overall Risk Score: {state.overall_risk_score:.2f}")
    lines.append(f"Confidence Level: {state.confidence_level}")
    lines.append(f"Requested Amount: ${state.loan_amount:,.2f}")
    if state.decision in {"APPROVED", "CONDITIONAL_APPROVAL"}:
        lines.append(f"Approved Amount: ${state.approved_amount:,.2f}")
        lines.append(f"Interest Rate: {state.approved_interest_rate:.2f}%")
        lines.append(f"Term: {state.approved_term_months} months")
        lines.append(f"Monthly Payment: ${state.monthly_payment:,.2f}")
        if state.conditions:
            lines.append("Conditions: " + "; ".join(state.conditions))
    else:
        if state.denial_reasons:
            lines.append("Denial Reasons: " + "; ".join(state.denial_reasons))
        if state.improvement_suggestions:
            lines.append("Improvement Suggestions: " + "; ".join(state.improvement_suggestions))

    rationale = state.coordination_summary.get("recommendation_summary") if state.coordination_summary else None
    if rationale:
        lines.append(f"Rationale: {rationale}")

    return "\n".join(lines)


def _record_notification(
    state: LoanApplicationState,
    notification_type: str,
    status: str,
    message: str,
) -> None:
    state.notifications_sent.append(
        {
            "type": notification_type,
            "status": status,
            "message": message,
            "timestamp": datetime.utcnow().isoformat(),
            "recipient": state.applicant_email,
        }
    )
