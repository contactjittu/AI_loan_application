"""
Collateral Evaluation Node

TODO: Implement collateral evaluation node wrapper
- Create collateral_evaluation_node function accepting LoanApplicationState
- Clone the state for safe modification
- Initialize CollateralEvaluatorAgent instance
- Call agent.analyze() with cloned state
- Update state.collateral_evaluation_results with agent result list
- Log collateral evaluation completion with adequacy level
- Handle errors and update state with error result structure
- Return updated state with collateral evaluation results
"""

from __future__ import annotations

import logging

from agents.collateral_evaluator_agent import CollateralEvaluatorAgent
from state import LoanApplicationState

logger = logging.getLogger("node.collateral_evaluation")


def collateral_evaluation_node(state: LoanApplicationState) -> LoanApplicationState:
    """Run collateral evaluation and update state."""
    updated = state.clone()
    try:
        agent = CollateralEvaluatorAgent()
        result = agent.analyze(updated)
        updated.collateral_evaluation_results = [result]
        updated.collateral_results = [result]
        logger.info("Collateral evaluation completed: adequacy=%s", result.get("collateral_adequacy"))
        return updated
    except Exception as exc:
        error_result = {"agent": "CollateralEvaluatorAgent", "status": "error", "error": str(exc)}
        updated.collateral_evaluation_results = [error_result]
        updated.collateral_results = [error_result]
        updated.error = str(exc)
        logger.error("Collateral evaluation failed: %s", str(exc))
        return updated
