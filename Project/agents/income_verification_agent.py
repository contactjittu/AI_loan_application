"""
Income Verification Agent

TODO: Implement income verification and stability analysis agent
- Create IncomeVerificationAgent class extending BaseAgent
- Initialize with IncomeVerifier verifier instance
- Implement analyze() method accepting LoanApplicationState
- Extract income parameters: annual income, monthly income, employment status, employment duration, loan amount, documents provided
- Call IncomeVerifier.verify_income() with extracted parameters
- Verify income documentation completeness
- Calculate income-to-loan ratio
- Assess employment stability based on duration and status (employed, self-employed, etc.)
- Determine verification status: VERIFIED, UNVERIFIED, INSUFFICIENT, FAILED
- Generate income score on 0-10 scale based on stability and adequacy
- Log verification results with status, income-to-loan ratio, and employment stability
- Handle errors and return error result structure with status
- Return structured verification results dictionary
"""

from __future__ import annotations

from typing import Any, Dict

from analyzers.income_verifier import IncomeVerifier
from agents.base_agent import BaseAgent
from state import LoanApplicationState


class IncomeVerificationAgent(BaseAgent):
    """Agent that coordinates income verification analysis."""

    def __init__(self):
        super().__init__("income_verification")
        self.analyzer = IncomeVerifier()

    def analyze(self, state_or_data: Any = None) -> Dict[str, Any]:
        """Analyze income verification using IncomeVerifier."""
        try:
            if isinstance(state_or_data, LoanApplicationState):
                app_data = _state_to_application_dict(state_or_data)
                result = self.analyzer.verify_income(app_data)
            else:
                result = self.analyzer.verify_income(state_or_data or {})

            self.logger.info(
                "Income verification complete: status=%s ratio=%.2f stability=%s",
                result.get("verification_status"),
                result.get("income_to_loan_ratio", 0.0),
                result.get("employment_stability"),
            )
            return result
        except Exception as exc:
            self.logger.error("Income verification failed: %s", str(exc))
            return {
                "agent": "IncomeVerificationAgent",
                "status": "error",
                "error": str(exc),
            }


def _state_to_application_dict(state: LoanApplicationState) -> Dict[str, Any]:
    app_data: Dict[str, Any] = {}
    if isinstance(state.application_data, dict):
        app_data.update(state.application_data)

    app_data.setdefault("annual_income", state.annual_income)
    app_data.setdefault("monthly_income", state.monthly_income)
    app_data.setdefault("employment_status", state.employment_status)
    app_data.setdefault("employment_duration_months", state.employment_duration_months)
    app_data.setdefault("loan_amount", state.loan_amount)
    app_data.setdefault("income_documents_provided", state.income_documents_provided)
    return app_data
