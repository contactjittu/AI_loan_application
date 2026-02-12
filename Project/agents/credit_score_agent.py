"""
Credit Score Analyzer Agent

TODO: Implement credit score analysis agent for loan applications
- Create CreditScoreAgent class extending BaseAgent
- Initialize with CreditScoreAnalyzer analyzer instance
- Implement analyze() method accepting LoanApplicationState or dict (backward compatibility)
- Extract credit parameters: credit score, loan amount, loan purpose, existing debts
- Call CreditScoreAnalyzer.analyze_credit() with extracted parameters
- Analyze credit score and assign credit rating (excellent/good/fair/poor/very_poor)
- Determine risk level based on credit score ranges
- Calculate credit score value on 0-10 scale
- Recommend appropriate interest rate based on creditworthiness
- Log analysis results with score, rating, and risk level
- Handle errors and return error result structure with status
- Return structured credit analysis results dictionary
"""

from __future__ import annotations

from typing import Any, Dict

from analyzers.credit_score_analyzer import CreditScoreAnalyzer
from agents.base_agent import BaseAgent
from state import LoanApplicationState


class CreditScoreAgent(BaseAgent):
    """Agent that coordinates credit score analysis."""

    def __init__(self):
        super().__init__("credit_score")
        self.analyzer = CreditScoreAnalyzer()

    def analyze(self, state_or_data: Any = None) -> Dict[str, Any]:
        """Analyze credit score using the CreditScoreAnalyzer."""
        try:
            if isinstance(state_or_data, LoanApplicationState):
                app_data = _state_to_application_dict(state_or_data)
                result = self.analyzer.analyze_credit(app_data)
            else:
                result = self.analyzer.analyze_credit(state_or_data or {})

            self.logger.info(
                "Credit analysis complete: rating=%s score=%.2f risk=%s",
                result.get("credit_rating"),
                result.get("credit_score_value", 0.0),
                result.get("risk_level"),
            )
            return result
        except Exception as exc:
            self.logger.error("Credit analysis failed: %s", str(exc))
            return {
                "agent": "CreditScoreAgent",
                "status": "error",
                "error": str(exc),
            }


def _state_to_application_dict(state: LoanApplicationState) -> Dict[str, Any]:
    app_data: Dict[str, Any] = {}
    if isinstance(state.application_data, dict):
        app_data.update(state.application_data)

    app_data.setdefault("credit_score", state.credit_score)
    app_data.setdefault("loan_amount", state.loan_amount)
    app_data.setdefault("loan_purpose", state.loan_purpose)
    app_data.setdefault("existing_debts", state.existing_debts)
    return app_data
