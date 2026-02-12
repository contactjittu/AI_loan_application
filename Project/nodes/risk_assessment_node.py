"""
Risk Assessment Node

TODO: Implement risk assessment node wrapper
- Create risk_assessment_node function accepting LoanApplicationState
- Clone the state for safe modification
- Initialize RiskAssessmentAgent instance
- Call agent.analyze() with cloned state
- Update state.risk_assessment_results with agent result list
- Log risk assessment completion with risk level and score
- Handle errors and update state with error result structure
- Return updated state with risk assessment results
"""

from __future__ import annotations

import logging

from agents.risk_assessment_agent import RiskAssessmentAgent
from state import LoanApplicationState

logger = logging.getLogger("node.risk_assessment")


def risk_assessment_node(state: LoanApplicationState) -> LoanApplicationState:
    """Run risk assessment and update state."""
    updated = state.clone()
    try:
        agent = RiskAssessmentAgent()
        result = agent.analyze(updated)
        updated.risk_assessment_results = [result]
        updated.risk_results = [result]
        logger.info(
            "Risk assessment completed: score=%.2f level=%s",
            result.get("risk_score", 0.0),
            result.get("risk_level"),
        )
        return updated
    except Exception as exc:
        error_result = {"agent": "RiskAssessmentAgent", "status": "error", "error": str(exc)}
        updated.risk_assessment_results = [error_result]
        updated.risk_results = [error_result]
        updated.error = str(exc)
        logger.error("Risk assessment failed: %s", str(exc))
        return updated
