"""
Debt-to-Income Ratio Agent

TODO: Implement DTI calculation and analysis agent
- Create DebtToIncomeAgent class extending BaseAgent
- Initialize with DTICalculator calculator instance
- Implement analyze() method accepting LoanApplicationState
- Extract DTI parameters: monthly income, monthly debt payments, loan amount, loan term, interest rate, existing debts
- Call DTICalculator.calculate_dti() with extracted parameters
- Calculate current DTI ratio from existing debts
- Calculate projected DTI ratio including new loan payment
- Determine DTI level: excellent, good, acceptable, high, very_high, critical
- Generate DTI score on 0-10 scale
- Assess loan affordability based on DTI thresholds
- Calculate maximum affordable loan amount
- Log DTI analysis results with current DTI, new DTI, and level
- Handle errors and return error result structure with status
- Return structured DTI analysis dictionary
"""

from __future__ import annotations

from typing import Any, Dict

from analyzers.dti_calculator import DTICalculator
from agents.base_agent import BaseAgent
from state import LoanApplicationState
from config import ConfigManager


class DebtToIncomeAgent(BaseAgent):
    """Agent that coordinates DTI calculation and analysis."""

    def __init__(self):
        super().__init__("debt_to_income")
        self.analyzer = DTICalculator()
        self.config = ConfigManager()

    def analyze(self, state_or_data: Any = None) -> Dict[str, Any]:
        """Analyze DTI using DTICalculator."""
        try:
            if isinstance(state_or_data, LoanApplicationState):
                app_data = _state_to_application_dict(state_or_data, self.config)
                result = self.analyzer.calculate_dti(app_data)
            else:
                result = self.analyzer.calculate_dti(state_or_data or {})

            self.logger.info(
                "DTI analysis complete: current=%.2f new=%.2f level=%s",
                result.get("current_dti_ratio", 0.0),
                result.get("new_dti_ratio", 0.0),
                result.get("dti_level"),
            )
            return result
        except Exception as exc:
            self.logger.error("DTI analysis failed: %s", str(exc))
            return {
                "agent": "DebtToIncomeAgent",
                "status": "error",
                "error": str(exc),
            }


def _state_to_application_dict(
    state: LoanApplicationState,
    config: ConfigManager,
) -> Dict[str, Any]:
    app_data: Dict[str, Any] = {}
    if isinstance(state.application_data, dict):
        app_data.update(state.application_data)

    monthly_income = state.monthly_income or (state.annual_income / 12 if state.annual_income else 0.0)
    interest_rate = state.requested_interest_rate or config.get("BASE_INTEREST_RATE", 5.0)

    app_data.setdefault("monthly_income", monthly_income)
    app_data.setdefault("monthly_debt_payments", state.monthly_debt_payments)
    app_data.setdefault("loan_amount", state.loan_amount)
    app_data.setdefault("loan_term_months", state.loan_term_months or 360)
    app_data.setdefault("requested_interest_rate", interest_rate)
    app_data.setdefault("existing_debts", state.existing_debts)
    return app_data
