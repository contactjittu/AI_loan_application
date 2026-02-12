"""
Collateral Evaluator Agent

TODO: Implement collateral evaluation agent for loan applications
- Create CollateralEvaluatorAgent class extending BaseAgent
- Initialize with CollateralEvaluator analyzer instance
- Implement analyze() method accepting LoanApplicationState
- Extract collateral parameters: type, value, details, loan amount, purpose
- Call CollateralEvaluator.evaluate_collateral() with extracted parameters
- Calculate loan-to-value (LTV) ratio
- Determine collateral adequacy (excellent/good/fair/poor/insufficient/none)
- Generate collateral score (0-10 scale)
- Log evaluation results with collateral type, LTV, and adequacy
- Handle errors and return error result structure with status
- Return structured evaluation results dictionary
"""

from __future__ import annotations

from typing import Any, Dict

from analyzers.collateral_evaluator import CollateralEvaluator
from agents.base_agent import BaseAgent
from state import LoanApplicationState


class CollateralEvaluatorAgent(BaseAgent):
    """Agent that coordinates collateral evaluation."""

    def __init__(self):
        super().__init__("collateral_evaluator")
        self.analyzer = CollateralEvaluator()

    def analyze(self, state_or_data: Any = None) -> Dict[str, Any]:
        """Analyze collateral using CollateralEvaluator."""
        try:
            if isinstance(state_or_data, LoanApplicationState):
                app_data = _state_to_application_dict(state_or_data)
                result = self.analyzer.evaluate_collateral(app_data)
            else:
                result = self.analyzer.evaluate_collateral(state_or_data or {})

            self.logger.info(
                "Collateral evaluation complete: type=%s ltv=%.2f adequacy=%s",
                result.get("collateral_type"),
                result.get("ltv_ratio", 0.0),
                result.get("collateral_adequacy"),
            )
            return result
        except Exception as exc:
            self.logger.error("Collateral evaluation failed: %s", str(exc))
            return {
                "agent": "CollateralEvaluatorAgent",
                "status": "error",
                "error": str(exc),
            }


def _state_to_application_dict(state: LoanApplicationState) -> Dict[str, Any]:
    app_data: Dict[str, Any] = {}
    if isinstance(state.application_data, dict):
        app_data.update(state.application_data)

    app_data.setdefault("collateral_type", state.collateral_type)
    app_data.setdefault("collateral_value", state.collateral_value)
    app_data.setdefault("collateral_details", state.collateral_details)
    app_data.setdefault("loan_amount", state.loan_amount)
    app_data.setdefault("loan_purpose", state.loan_purpose)
    return app_data
