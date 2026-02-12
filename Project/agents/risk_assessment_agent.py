"""
Risk Assessment Agent

TODO: Implement comprehensive risk assessment agent
- Create RiskAssessmentAgent class extending BaseAgent
- Initialize with RiskAssessor assessor instance
- Implement analyze() method accepting LoanApplicationState
- Extract all risk parameters: credit score, annual income, monthly debt payments, loan amount, loan purpose, employment status, employment duration, collateral type, collateral value, existing debts
- Call RiskAssessor.assess_risk() with all extracted parameters
- Aggregate credit, income, DTI, and collateral factors
- Calculate overall risk score (0-10 scale, higher is better)
- Determine risk level: LOW, MODERATE, HIGH, VERY_HIGH
- Estimate default probability based on risk factors
- Identify specific risk factors affecting the application
- Generate risk mitigation recommendations
- Log risk assessment results with risk score, level, and default probability
- Handle errors and return error result structure with status
- Return structured risk assessment dictionary with probability metrics
"""

from __future__ import annotations

from typing import Any, Dict

from analyzers.risk_assessor import RiskAssessor
from agents.base_agent import BaseAgent
from state import LoanApplicationState


class RiskAssessmentAgent(BaseAgent):
    """Agent that coordinates comprehensive risk assessment."""

    def __init__(self):
        super().__init__("risk_assessment")
        self.analyzer = RiskAssessor()

    def analyze(self, state_or_data: Any = None) -> Dict[str, Any]:
        """Analyze risk using RiskAssessor."""
        try:
            if isinstance(state_or_data, LoanApplicationState):
                app_data = _state_to_application_dict(state_or_data)
                result = self.analyzer.assess_risk(app_data)
            else:
                result = self.analyzer.assess_risk(state_or_data or {})

            self.logger.info(
                "Risk assessment complete: score=%.2f level=%s default=%.2f",
                result.get("risk_score", 0.0),
                result.get("risk_level"),
                result.get("default_probability", 0.0),
            )
            return result
        except Exception as exc:
            self.logger.error("Risk assessment failed: %s", str(exc))
            return {
                "agent": "RiskAssessmentAgent",
                "status": "error",
                "error": str(exc),
            }


def _state_to_application_dict(state: LoanApplicationState) -> Dict[str, Any]:
    app_data: Dict[str, Any] = {}
    if isinstance(state.application_data, dict):
        app_data.update(state.application_data)

    app_data.setdefault("credit_score", state.credit_score)
    app_data.setdefault("annual_income", state.annual_income)
    app_data.setdefault("monthly_debt_payments", state.monthly_debt_payments)
    app_data.setdefault("loan_amount", state.loan_amount)
    app_data.setdefault("loan_purpose", state.loan_purpose)
    app_data.setdefault("employment_status", state.employment_status)
    app_data.setdefault("employment_duration_months", state.employment_duration_months)
    app_data.setdefault("collateral_type", state.collateral_type)
    app_data.setdefault("collateral_value", state.collateral_value)
    app_data.setdefault("existing_debts", state.existing_debts)
    return app_data
