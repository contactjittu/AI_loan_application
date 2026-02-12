"""
Coordination Node

TODO: Implement coordination node wrapper for aggregating all analysis results
- Create coordination_node function accepting LoanApplicationState
- Clone the state for safe modification
- Initialize CoordinatorAgent instance
- Call agent.analyze() with cloned state containing all prior analysis results
- Update state.coordination_summary with coordination result
- Extract and update decision, overall_risk_score, confidence_level from result
- Update state.decision_metrics with component scores
- Update approved loan terms: approved_amount, approved_interest_rate, approved_term_months, monthly_payment
- Update conditions and denial_reasons lists
- Update critical issue flags: has_critical_issues, critical_reason
- Log coordination completion with decision, risk score, and confidence
- Handle errors and update state with error result and ERROR decision
- Return updated state with final coordination and decision data
"""

from __future__ import annotations

import logging

from agents.coordinator_agent import CoordinatorAgent
from state import LoanApplicationState

logger = logging.getLogger("node.coordination")


def coordination_node(state: LoanApplicationState) -> LoanApplicationState:
    """Aggregate analysis results and update decision fields."""
    updated = state.clone()
    try:
        agent = CoordinatorAgent()
        summary = agent.analyze(updated)
        updated.coordination_summary = summary
        updated.decision = summary.get("decision", updated.decision)
        updated.overall_risk_score = summary.get("overall_risk_score", updated.overall_risk_score)
        updated.confidence_level = summary.get("confidence_level", updated.confidence_level)
        updated.decision_metrics = summary.get("component_scores", updated.decision_metrics)
        updated.approved_amount = summary.get("approved_amount", updated.approved_amount)
        updated.approved_interest_rate = summary.get("approved_interest_rate", updated.approved_interest_rate)
        updated.approved_term_months = summary.get("approved_term_months", updated.approved_term_months)
        updated.monthly_payment = summary.get("monthly_payment", updated.monthly_payment)
        updated.conditions = summary.get("conditions", updated.conditions)
        updated.denial_reasons = summary.get("denial_reasons", updated.denial_reasons)
        updated.has_critical_issues = summary.get("has_critical_issues", updated.has_critical_issues)
        updated.critical_reason = summary.get("critical_reason", updated.critical_reason)
        updated.improvement_suggestions = summary.get(
            "improvement_suggestions", updated.improvement_suggestions
        )

        logger.info(
            "Coordination completed: decision=%s score=%.2f confidence=%s",
            updated.decision,
            updated.overall_risk_score or 0.0,
            updated.confidence_level,
        )
        return updated
    except Exception as exc:
        updated.error = str(exc)
        updated.decision = "ERROR"
        logger.error("Coordination failed: %s", str(exc))
        return updated
