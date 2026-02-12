"""
Loan Application Processor - Main Entry Point

TODO: Implement main entry point for multi-agent loan application processing system
- Import required modules: argparse, logging, datetime, sys
- Import LoanApplicationState from state module
- Import build_loan_processing_workflow from workflows module
- Import setup_logging from utils.logging_utils
- Import ConfigManager from config module

- Create test scenario functions:
  - create_excellent_applicant() - Returns LoanApplicationState with excellent creditworthiness:
    - High credit score (780), good income ($120k), low DTI, property collateral
  - create_moderate_risk_applicant() - Returns LoanApplicationState with moderate risk:
    - Medium credit score (650), moderate income ($50k), higher DTI, vehicle collateral
  - create_high_risk_applicant() - Returns LoanApplicationState with high risk (likely denial):
    - Low credit score (550), lower income ($35k), high DTI, no collateral, missing documentation

- Implement print_loan_decision_summary() function:
  - Print application details: ID, applicant name, loan amount, purpose, credit score, income
  - Print decision: APPROVED, DENIED, or CONDITIONAL_APPROVAL
  - Print overall risk score and confidence level
  - Print component scores from decision_metrics
  - Print decision rationale from coordination_summary
  - For approvals: print approved amount, interest rate, term, monthly payment, conditions
  - For denials: print denial reasons and improvement suggestions
  - Print detailed analysis from all agents (credit, income, DTI, collateral, risk)

- Implement main() function:
  - Setup argument parser with options:
    - --scenario: excellent, moderate, high-risk (default: excellent)
    - --log-level: DEBUG, INFO, WARNING, ERROR (default: INFO)
    - --log-file: optional log file path
    - --workers: maximum parallel workers (default: 5)
  - Setup logging with specified level and file
  - Load configuration using ConfigManager
  - Create initial state based on selected scenario
  - Build workflow using build_loan_processing_workflow
  - Execute workflow with initial state
  - Print decision summary using print_loan_decision_summary
  - Log completion with decision and risk score
  - Print notification status
  - Handle KeyboardInterrupt and exceptions
  - Return appropriate exit codes (0 success, 130 interrupted, 1 error)

- Add if __name__ == "__main__": sys.exit(main())
"""

from __future__ import annotations

import argparse
import logging
import sys
from datetime import datetime
from typing import Dict, Any

from config import ConfigManager
from state import LoanApplicationState
from utils.logging_utils import setup_logging

try:
    from workflows.loan_workflow import build_loan_processing_workflow
except Exception:
    from workflow.loan_workflow import build_loan_processing_workflow

logger = logging.getLogger("main")


def create_excellent_applicant() -> LoanApplicationState:
    return LoanApplicationState(
        application_id="LOAN-EXCELLENT-001",
        applicant_name="Sarah Johnson",
        applicant_email="sarah.johnson@example.com",
        timestamp=datetime.utcnow().isoformat(),
        loan_amount=250000,
        loan_purpose="home",
        loan_term_months=360,
        requested_interest_rate=4.5,
        applicant_age=35,
        employment_status="employed",
        employment_duration_months=60,
        annual_income=120000,
        credit_score=780,
        monthly_debt_payments=500,
        collateral_type="property",
        collateral_value=300000,
        income_documents_provided=True,
    )


def create_moderate_risk_applicant() -> LoanApplicationState:
    return LoanApplicationState(
        application_id="LOAN-MODERATE-001",
        applicant_name="Michael Brown",
        applicant_email="michael.brown@example.com",
        timestamp=datetime.utcnow().isoformat(),
        loan_amount=35000,
        loan_purpose="auto",
        loan_term_months=60,
        requested_interest_rate=7.0,
        applicant_age=29,
        employment_status="employed",
        employment_duration_months=18,
        annual_income=50000,
        credit_score=650,
        monthly_debt_payments=1200,
        collateral_type="vehicle",
        collateral_value=20000,
        income_documents_provided=True,
    )


def create_high_risk_applicant() -> LoanApplicationState:
    return LoanApplicationState(
        application_id="LOAN-HIGH-RISK-001",
        applicant_name="Alex Lee",
        applicant_email="alex.lee@example.com",
        timestamp=datetime.utcnow().isoformat(),
        loan_amount=15000,
        loan_purpose="personal",
        loan_term_months=48,
        requested_interest_rate=12.0,
        applicant_age=42,
        employment_status="self-employed",
        employment_duration_months=6,
        annual_income=35000,
        credit_score=550,
        monthly_debt_payments=1500,
        collateral_type="none",
        collateral_value=0.0,
        income_documents_provided=False,
    )


def print_loan_decision_summary(state: LoanApplicationState) -> None:
    print("\nLoan Application Summary")
    print("-" * 40)
    print(f"Application ID: {state.application_id}")
    print(f"Applicant: {state.applicant_name}")
    print(f"Loan Amount: ${state.loan_amount:,.2f}")
    print(f"Purpose: {state.loan_purpose}")
    print(f"Credit Score: {state.credit_score}")
    print(f"Annual Income: ${state.annual_income:,.2f}")

    print("\nDecision")
    print("-" * 40)
    print(f"Decision: {state.decision}")
    print(f"Overall Risk Score: {state.overall_risk_score:.2f}")
    print(f"Confidence Level: {state.confidence_level}")

    if state.decision_metrics:
        print("\nComponent Scores:")
        for key, value in state.decision_metrics.items():
            print(f"  {key.title()}: {value:.2f}")

    rationale = state.coordination_summary.get("recommendation_summary") if state.coordination_summary else None
    if rationale:
        print(f"\nRationale: {rationale}")

    if state.decision in {"APPROVED", "CONDITIONAL_APPROVAL"}:
        print("\nApproved Terms:")
        print(f"  Amount: ${state.approved_amount:,.2f}")
        print(f"  Interest Rate: {state.approved_interest_rate:.2f}%")
        print(f"  Term: {state.approved_term_months} months")
        print(f"  Monthly Payment: ${state.monthly_payment:,.2f}")
        if state.conditions:
            print("  Conditions:")
            for condition in state.conditions:
                print(f"    - {condition}")
    else:
        if state.denial_reasons:
            print("\nDenial Reasons:")
            for reason in state.denial_reasons:
                print(f"  - {reason}")
        if state.improvement_suggestions:
            print("\nImprovement Suggestions:")
            for suggestion in state.improvement_suggestions:
                print(f"  - {suggestion}")


def main() -> int:
    parser = argparse.ArgumentParser(description="AI Loan Application Processor")
    parser.add_argument("--scenario", choices=["excellent", "moderate", "high-risk"], default="excellent")
    parser.add_argument("--log-level", default="INFO")
    parser.add_argument("--log-file", default=None)
    parser.add_argument("--workers", type=int, default=5)
    args = parser.parse_args()

    setup_logging(args.log_level, args.log_file)
    config = ConfigManager()
    logger.info("Config loaded with %s keys", len(config.get_all()))

    if args.scenario == "excellent":
        initial_state = create_excellent_applicant()
    elif args.scenario == "moderate":
        initial_state = create_moderate_risk_applicant()
    else:
        initial_state = create_high_risk_applicant()

    workflow = build_loan_processing_workflow(max_workers=args.workers)
    final_state = workflow.run(initial_state)

    print_loan_decision_summary(final_state)
    logger.info(
        "Workflow complete: decision=%s risk=%.2f",
        final_state.decision,
        final_state.overall_risk_score,
    )

    if final_state.notifications_sent:
        last_notification = final_state.notifications_sent[-1]
        print(f"\nNotification status: {last_notification.get('status')}")
    return 0 if not final_state.error else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\nInterrupted by user.")
        sys.exit(130)
    except Exception as exc:
        print(f"\nError: {exc}")
        sys.exit(1)
