"""
Coordinator Agent

TODO: Implement coordinator agent to synthesize all analysis results
- Create CoordinatorAgent class extending BaseAgent
- Initialize with ConfigManager for decision thresholds
- Implement analyze() method accepting LoanApplicationState with all agent results
- Extract component scores from credit, income, DTI, collateral, and risk results
- Calculate weighted overall risk score (credit: 25%, income: 20%, DTI: 20%, collateral: 15%, risk: 20%)
- Check for critical issues (low credit, failed income verification, critical DTI)
- Make final decision: APPROVED, DENIED, or CONDITIONAL_APPROVAL based on thresholds
- Calculate approved loan terms (amount, interest rate, term, monthly payment)
- Generate approval conditions for conditional approvals
- Generate denial reasons for denied applications
- Generate improvement suggestions for applicants
- Calculate confidence level based on component score variance
- Generate human-readable decision rationale
- Return comprehensive coordination summary with decision, terms, and rationale
- Handle errors and return error result structure
"""

from __future__ import annotations

from typing import Any, Dict, List

from agents.base_agent import BaseAgent
from analyzers.dti_calculator import DTICalculator
from config import ConfigManager
from state import LoanApplicationState


class CoordinatorAgent(BaseAgent):
    """Aggregate all analysis results and make a recommendation."""

    def __init__(self):
        super().__init__("coordinator")
        self.config = ConfigManager()
        self.dti_calculator = DTICalculator()

    def analyze(self, state_or_data: Any = None) -> Dict[str, Any]:
        """Aggregate results and determine decision."""
        try:
            if not isinstance(state_or_data, LoanApplicationState):
                return self._error_result("CoordinatorAgent expects LoanApplicationState")

            state = state_or_data
            component_scores = self._extract_component_scores(state)
            overall_risk_score = self._calculate_overall_score(component_scores)
            critical_issues, critical_reason = self._identify_critical_issues(state, component_scores)
            decision = self._determine_decision(overall_risk_score, critical_issues)

            approved_amount, approved_rate, approved_term, monthly_payment = (
                self._calculate_terms(state, component_scores, decision)
            )

            conditions = self._build_conditions(state, component_scores, decision)
            denial_reasons = self._build_denial_reasons(state, component_scores, decision, critical_reason)
            improvement_suggestions = self._build_improvement_suggestions(state, component_scores, decision)
            confidence_level = self._calculate_confidence_level(component_scores)

            summary = {
                "agent": "CoordinatorAgent",
                "status": "success",
                "overall_risk_score": overall_risk_score,
                "component_scores": component_scores,
                "decision": decision,
                "confidence_level": confidence_level,
                "approved_amount": approved_amount,
                "approved_interest_rate": approved_rate,
                "approved_term_months": approved_term,
                "monthly_payment": monthly_payment,
                "conditions": conditions,
                "denial_reasons": denial_reasons,
                "improvement_suggestions": improvement_suggestions,
                "has_critical_issues": critical_issues,
                "critical_reason": critical_reason,
                "recommendation_summary": self._build_recommendation_summary(
                    decision, overall_risk_score, confidence_level, conditions, denial_reasons
                ),
                "key_strengths": self._build_key_strengths(component_scores),
                "key_concerns": self._build_key_concerns(component_scores, critical_reason),
            }

            self.logger.info(
                "Coordination complete: decision=%s score=%.2f confidence=%s",
                decision,
                overall_risk_score,
                confidence_level,
            )
            return summary
        except Exception as exc:
            self.logger.error("Coordination failed: %s", str(exc))
            return self._error_result(str(exc))

    def _error_result(self, message: str) -> Dict[str, Any]:
        return {
            "agent": "CoordinatorAgent",
            "status": "error",
            "error": message,
        }

    def _extract_component_scores(self, state: LoanApplicationState) -> Dict[str, float]:
        credit_score = _extract_score(state.credit_analysis_results, "credit_score_value")
        income_score = _extract_score(state.income_verification_results, "income_score")
        dti_score = _extract_score(state.debt_to_income_results, "dti_score")
        collateral_score = _extract_score(state.collateral_evaluation_results, "collateral_score")
        risk_score = _extract_score(state.risk_assessment_results, "risk_score")

        return {
            "credit": credit_score,
            "income": income_score,
            "dti": dti_score,
            "collateral": collateral_score,
            "risk": risk_score,
        }

    def _calculate_overall_score(self, component_scores: Dict[str, float]) -> float:
        weights = {
            "credit": 0.25,
            "income": 0.20,
            "dti": 0.20,
            "collateral": 0.15,
            "risk": 0.20,
        }
        weighted_sum = 0.0
        weight_total = 0.0
        for key, weight in weights.items():
            score = component_scores.get(key, 0.0)
            weighted_sum += score * weight
            weight_total += weight
        return weighted_sum / weight_total if weight_total else 0.0

    def _identify_critical_issues(
        self,
        state: LoanApplicationState,
        component_scores: Dict[str, float],
    ) -> (bool, str):
        credit_rating = _extract_value(state.credit_analysis_results, "credit_rating")
        verification_status = _extract_value(state.income_verification_results, "verification_status")
        dti_level = _extract_value(state.debt_to_income_results, "dti_level")

        if credit_rating in {"VERY_POOR", "POOR"} or component_scores.get("credit", 0.0) < 3.0:
            return True, "Credit score below minimum thresholds"
        if verification_status in {"INSUFFICIENT_INCOME", "EMPLOYMENT_CONCERN"}:
            return True, "Income verification concerns"
        if dti_level == "CRITICAL":
            return True, "Debt-to-income ratio is critical"
        return False, ""

    def _determine_decision(self, overall_score: float, has_critical_issues: bool) -> str:
        if has_critical_issues:
            return "DENIED"

        auto_approve = self.config.get("AUTO_APPROVE_RISK_SCORE", 8.0)
        min_approve = self.config.get("MIN_APPROVAL_RISK_SCORE", 5.0)

        if overall_score >= auto_approve:
            return "APPROVED"
        if overall_score >= min_approve:
            return "CONDITIONAL_APPROVAL"
        return "DENIED"

    def _calculate_terms(
        self,
        state: LoanApplicationState,
        component_scores: Dict[str, float],
        decision: str,
    ) -> (float, float, int, float):
        requested_amount = state.loan_amount or 0.0
        approved_amount = requested_amount
        approved_term = state.loan_term_months or 360

        recommended_rate = _extract_value(state.credit_analysis_results, "recommended_interest_rate")
        approved_rate = recommended_rate if recommended_rate is not None else self.config.get("BASE_INTEREST_RATE", 5.0)

        if decision == "CONDITIONAL_APPROVAL":
            max_affordable = _extract_value(state.debt_to_income_results, "max_affordable_loan")
            if max_affordable and max_affordable > 0:
                approved_amount = min(approved_amount, max_affordable)

        monthly_payment = self.dti_calculator._calculate_monthly_payment(
            approved_amount, approved_rate, approved_term
        )
        return approved_amount, approved_rate, approved_term, monthly_payment

    def _build_conditions(
        self,
        state: LoanApplicationState,
        component_scores: Dict[str, float],
        decision: str,
    ) -> List[str]:
        if decision != "CONDITIONAL_APPROVAL":
            return []

        conditions: List[str] = []
        if _extract_value(state.income_verification_results, "verification_status") != "VERIFIED":
            conditions.append("Provide additional income documentation")
        if _extract_value(state.debt_to_income_results, "dti_level") in {"HIGH", "CRITICAL"}:
            conditions.append("Reduce existing debt to improve DTI ratio")
        if _extract_value(state.collateral_evaluation_results, "collateral_adequacy") in {
            "INSUFFICIENT",
            "MISSING_REQUIRED",
        }:
            conditions.append("Provide additional collateral or reduce loan amount")
        if component_scores.get("credit", 0.0) < 6.0:
            conditions.append("Consider a co-signer or improve credit history")
        return conditions

    def _build_denial_reasons(
        self,
        state: LoanApplicationState,
        component_scores: Dict[str, float],
        decision: str,
        critical_reason: str,
    ) -> List[str]:
        if decision != "DENIED":
            return []

        reasons = []
        if critical_reason:
            reasons.append(critical_reason)
        if component_scores.get("credit", 0.0) < 5.0:
            reasons.append("Credit score is below required threshold")
        if component_scores.get("dti", 0.0) < 4.0:
            reasons.append("Debt-to-income ratio exceeds maximum limits")
        if component_scores.get("income", 0.0) < 4.0:
            reasons.append("Income verification did not meet requirements")
        if not reasons:
            reasons.append("Overall risk profile does not meet approval criteria")
        return reasons

    def _build_improvement_suggestions(
        self,
        state: LoanApplicationState,
        component_scores: Dict[str, float],
        decision: str,
    ) -> List[str]:
        if decision == "APPROVED":
            return []

        suggestions = []
        if component_scores.get("credit", 0.0) < 6.0:
            suggestions.append("Improve credit score by reducing balances and paying on time")
        if component_scores.get("income", 0.0) < 6.0:
            suggestions.append("Increase or document income sources")
        if component_scores.get("dti", 0.0) < 6.0:
            suggestions.append("Pay down existing debts to lower DTI ratio")
        if _extract_value(state.collateral_evaluation_results, "collateral_adequacy") in {
            "INSUFFICIENT",
            "MISSING_REQUIRED",
        }:
            suggestions.append("Provide stronger collateral or reduce the loan amount")
        if not suggestions:
            suggestions.append("Reapply in 6-12 months with improved financial profile")
        return suggestions

    def _calculate_confidence_level(self, component_scores: Dict[str, float]) -> str:
        scores = [score for score in component_scores.values() if score > 0]
        if not scores:
            return "LOW"
        avg = sum(scores) / len(scores)
        variance = sum((score - avg) ** 2 for score in scores) / len(scores)
        if variance < 1.0:
            return "HIGH"
        if variance < 3.0:
            return "MEDIUM"
        return "LOW"

    def _build_recommendation_summary(
        self,
        decision: str,
        overall_score: float,
        confidence: str,
        conditions: List[str],
        denial_reasons: List[str],
    ) -> str:
        if decision == "APPROVED":
            return f"Approved with overall risk score {overall_score:.2f} and {confidence} confidence."
        if decision == "CONDITIONAL_APPROVAL":
            return (
                f"Conditional approval with overall risk score {overall_score:.2f}. "
                f"Conditions: {', '.join(conditions) or 'None specified'}."
            )
        return f"Denied due to: {', '.join(denial_reasons) or 'insufficient criteria'}."

    def _build_key_strengths(self, component_scores: Dict[str, float]) -> List[str]:
        strengths = []
        if component_scores.get("credit", 0.0) >= 7.5:
            strengths.append("Strong credit profile")
        if component_scores.get("income", 0.0) >= 7.5:
            strengths.append("Solid income verification")
        if component_scores.get("dti", 0.0) >= 7.5:
            strengths.append("Healthy debt-to-income ratio")
        if component_scores.get("collateral", 0.0) >= 7.0:
            strengths.append("Adequate collateral coverage")
        if component_scores.get("risk", 0.0) >= 7.5:
            strengths.append("Low overall risk assessment")
        return strengths

    def _build_key_concerns(
        self,
        component_scores: Dict[str, float],
        critical_reason: str,
    ) -> List[str]:
        concerns = []
        if critical_reason:
            concerns.append(critical_reason)
        if component_scores.get("credit", 0.0) < 5.0:
            concerns.append("Weak credit profile")
        if component_scores.get("income", 0.0) < 5.0:
            concerns.append("Income verification concerns")
        if component_scores.get("dti", 0.0) < 5.0:
            concerns.append("High debt-to-income ratio")
        if component_scores.get("collateral", 0.0) < 5.0:
            concerns.append("Collateral coverage concerns")
        if component_scores.get("risk", 0.0) < 5.0:
            concerns.append("Elevated overall risk")
        return concerns


def _extract_score(results: List[Dict[str, Any]], key: str) -> float:
    if not results:
        return 0.0
    for result in results:
        if key in result:
            return float(result.get(key, 0.0))
    return 0.0


def _extract_value(results: List[Dict[str, Any]], key: str) -> Any:
    if not results:
        return None
    for result in results:
        if key in result:
            return result.get(key)
    return None
