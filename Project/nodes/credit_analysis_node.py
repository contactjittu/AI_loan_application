"""
Credit Analysis Node

TODO: Implement credit analysis node wrapper
- Create credit_analysis_node function accepting LoanApplicationState
- Clone the state for safe modification
- Initialize CreditScoreAgent instance
- Call agent.analyze() with cloned state
- Update state.credit_analysis_results with agent result list
- Log credit analysis completion with credit rating
- Handle errors and update state with error result structure
- Return updated state with credit analysis results
"""

from __future__ import annotations

import logging

from agents.credit_score_agent import CreditScoreAgent
from state import LoanApplicationState

logger = logging.getLogger("node.credit_analysis")


def credit_analysis_node(state: LoanApplicationState) -> LoanApplicationState:
    """Run credit analysis and update state."""
    updated = state.clone()
    try:
        agent = CreditScoreAgent()
        result = agent.analyze(updated)
        updated.credit_analysis_results = [result]
        updated.credit_results = [result]
        logger.info("Credit analysis completed: rating=%s", result.get("credit_rating"))
        return updated
    except Exception as exc:
        error_result = {"agent": "CreditScoreAgent", "status": "error", "error": str(exc)}
        updated.credit_analysis_results = [error_result]
        updated.credit_results = [error_result]
        updated.error = str(exc)
        logger.error("Credit analysis failed: %s", str(exc))
        return updated
