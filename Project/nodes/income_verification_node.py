"""
Income Verification Node

TODO: Implement income verification node wrapper
- Create income_verification_node function accepting LoanApplicationState
- Clone the state for safe modification
- Initialize IncomeVerificationAgent instance
- Call agent.analyze() with cloned state
- Update state.income_verification_results with agent result list
- Log income verification completion with verification status
- Handle errors and update state with error result structure
- Return updated state with income verification results
"""

from __future__ import annotations

import logging

from agents.income_verification_agent import IncomeVerificationAgent
from state import LoanApplicationState

logger = logging.getLogger("node.income_verification")


def income_verification_node(state: LoanApplicationState) -> LoanApplicationState:
    """Run income verification and update state."""
    updated = state.clone()
    try:
        agent = IncomeVerificationAgent()
        result = agent.analyze(updated)
        updated.income_verification_results = [result]
        updated.income_results = [result]
        logger.info("Income verification completed: status=%s", result.get("verification_status"))
        return updated
    except Exception as exc:
        error_result = {"agent": "IncomeVerificationAgent", "status": "error", "error": str(exc)}
        updated.income_verification_results = [error_result]
        updated.income_results = [error_result]
        updated.error = str(exc)
        logger.error("Income verification failed: %s", str(exc))
        return updated
