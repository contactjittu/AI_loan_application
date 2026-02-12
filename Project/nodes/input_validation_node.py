"""
Input Validation Node

TODO: Implement input validation and enrichment node
- Create input_validation_node function accepting LoanApplicationState
- Clone the state for safe modification
- Validate required fields:
  - applicant_name is not empty
  - loan_amount is positive
  - credit_score is >= 300
  - annual_income is positive
- If validation errors exist, set state.error with error messages and return
- Enrich state with calculated values:
  - Calculate monthly_income from annual_income if not provided
  - Calculate monthly_debt_payments from existing_debts if not provided
- Update state.updated_at with current timestamp
- Log validation success with application_id, loan_amount, and credit_score
- Handle errors and update state.error with validation error message
- Return updated and validated state
"""

from __future__ import annotations

import logging
from datetime import datetime, UTC
from typing import List

from state import LoanApplicationState

logger = logging.getLogger("node.input_validation")


def input_validation_node(state: LoanApplicationState) -> LoanApplicationState:
    """Validate and enrich incoming loan application state."""
    try:
        updated = state.clone()
        _apply_application_data(updated)

        errors: List[str] = []
        if not updated.applicant_name:
            errors.append("Applicant name is required")
        if updated.loan_amount <= 0:
            errors.append("Loan amount must be positive")
        if updated.credit_score < 300:
            errors.append("Credit score must be at least 300")
        if updated.annual_income <= 0:
            errors.append("Annual income must be positive")

        if errors:
            updated.error = "; ".join(errors)
            logger.warning("Validation errors: %s", updated.error)
            return updated

        if not updated.monthly_income and updated.annual_income:
            updated.monthly_income = updated.annual_income / 12

        if not updated.monthly_debt_payments and updated.existing_debts:
            updated.monthly_debt_payments = _sum_monthly_debts(updated.existing_debts)

        updated.updated_at = datetime.now(UTC).isoformat()
        logger.info(
            "Validation complete for %s amount=%.2f credit=%s",
            updated.application_id,
            updated.loan_amount,
            updated.credit_score,
        )
        return updated
    except Exception as exc:
        updated = state.clone()
        updated.error = f"Validation error: {exc}"
        logger.error(updated.error)
        return updated


def _apply_application_data(state: LoanApplicationState) -> None:
    app_data = state.application_data or {}
    applicant = app_data.get("applicant", {}) if isinstance(app_data, dict) else {}

    state.applicant_name = state.applicant_name or applicant.get("name", "")
    state.applicant_email = state.applicant_email or applicant.get("email", "")
    state.applicant_age = state.applicant_age or applicant.get("age", 0)
    state.employment_status = state.employment_status or applicant.get("employment_status", "")

    state.application_id = state.application_id or app_data.get("application_id", "")
    state.loan_amount = state.loan_amount or app_data.get("loan_amount", 0.0)
    state.loan_purpose = state.loan_purpose or app_data.get("loan_purpose", "")
    state.loan_term_months = state.loan_term_months or app_data.get("loan_term_months", 0)
    state.requested_interest_rate = state.requested_interest_rate or app_data.get(
        "requested_interest_rate", 0.0
    )

    state.annual_income = state.annual_income or app_data.get("annual_income", 0.0)
    state.monthly_income = state.monthly_income or app_data.get("monthly_income", 0.0)
    state.credit_score = state.credit_score or app_data.get("credit_score", 0)
    state.monthly_debt_payments = state.monthly_debt_payments or app_data.get(
        "monthly_debt_payments", 0.0
    )
    state.existing_debts = state.existing_debts or app_data.get("existing_debts", [])

    collateral_info = app_data.get("collateral", {}) if isinstance(app_data, dict) else {}
    state.collateral_type = state.collateral_type or collateral_info.get("type", "")
    state.collateral_value = state.collateral_value or collateral_info.get("value", 0.0)
    state.collateral_details = state.collateral_details or collateral_info

    state.income_documents_provided = state.income_documents_provided or app_data.get(
        "income_documents_provided", False
    )


def _sum_monthly_debts(existing_debts: List[dict]) -> float:
    total = 0.0
    for debt in existing_debts:
        if isinstance(debt, dict):
            total += float(debt.get("monthly_payment", debt.get("payment", 0.0)))
    return total
