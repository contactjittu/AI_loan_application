"""
Debt-to-Income Calculation Node

TODO: Implement DTI calculation node wrapper
- Create dti_calculation_node function accepting LoanApplicationState
- Clone the state for safe modification
- Initialize DebtToIncomeAgent instance
- Call agent.analyze() with cloned state
- Update state.debt_to_income_results with agent result list
- Log DTI calculation completion with new DTI ratio
- Handle errors and update state with error result structure
- Return updated state with DTI calculation results
"""

from __future__ import annotations

import logging

from agents.debt_to_income_agent import DebtToIncomeAgent
from state import LoanApplicationState

logger = logging.getLogger("node.dti_calculation")


def dti_calculation_node(state: LoanApplicationState) -> LoanApplicationState:
    """Run DTI calculation and update state."""
    updated = state.clone()
    try:
        agent = DebtToIncomeAgent()
        result = agent.analyze(updated)
        updated.debt_to_income_results = [result]
        updated.dti_results = [result]
        logger.info("DTI calculation completed: new_dti=%.2f", result.get("new_dti_ratio", 0.0))
        return updated
    except Exception as exc:
        error_result = {"agent": "DebtToIncomeAgent", "status": "error", "error": str(exc)}
        updated.debt_to_income_results = [error_result]
        updated.dti_results = [error_result]
        updated.error = str(exc)
        logger.error("DTI calculation failed: %s", str(exc))
        return updated
