"""
Loan Application State - Shared State for Loan Processing Pipeline

TODO: Implement dataclass-based state management with clone and merge capabilities
- Import dataclasses: dataclass, field, asdict, is_dataclass
- Import typing: List, Dict, Any, Optional
- Import copy module for deep copying

- Create LoanApplicationState dataclass with fields:

  Basic application information:
  - application_id: str
  - applicant_name: str
  - applicant_email: str
  - timestamp: str

  Loan details:
  - loan_amount: float
  - loan_purpose: str (home, auto, personal, business, etc.)
  - loan_term_months: int
  - requested_interest_rate: float

  Applicant information:
  - applicant_age: int
  - employment_status: str (employed, self-employed, unemployed, retired)
  - employment_duration_months: int
  - employer_name: str

  Financial information:
  - annual_income: float
  - monthly_income: float
  - credit_score: int
  - existing_debts: List[Dict[str, Any]]
  - monthly_debt_payments: float
  - assets: List[Dict[str, Any]]
  - total_assets_value: float

  Collateral information:
  - collateral_type: str (property, vehicle, securities, none)
  - collateral_value: float
  - collateral_details: Dict[str, Any]

  Identity and verification:
  - identity_verified: bool
  - income_documents_provided: bool
  - address_verified: bool

  Analysis results (populated by agents):
  - credit_analysis_results: List[Dict[str, Any]]
  - income_verification_results: List[Dict[str, Any]]
  - debt_to_income_results: List[Dict[str, Any]]
  - collateral_evaluation_results: List[Dict[str, Any]]
  - risk_assessment_results: List[Dict[str, Any]]

  Backwards compatibility aliases:
  - credit_results: List[Dict[str, Any]]
  - income_results: List[Dict[str, Any]]
  - dti_results: List[Dict[str, Any]]
  - collateral_results: List[Dict[str, Any]]
  - risk_results: List[Dict[str, Any]]

  Coordination data:
  - coordination_summary: Dict[str, Any]

  Decision results:
  - decision: str (APPROVED, DENIED, CONDITIONAL_APPROVAL)
  - overall_risk_score: float
  - confidence_level: str
  - has_critical_issues: bool
  - critical_reason: str
  - decision_metrics: Dict[str, Any]

  Approval details:
  - approved_amount: float
  - approved_interest_rate: float
  - approved_term_months: int
  - conditions: List[str]
  - monthly_payment: float

  Denial/rejection details:
  - denial_reasons: List[str]
  - improvement_suggestions: List[str]

  Workflow metadata:
  - notifications_sent: List[Dict[str, Any]]
  - error: str
  - workflow_complete: bool
  - updated_at: str

  Extra metadata:
  - metadata: Dict[str, Any]
  - application_data: Dict[str, Any] (for testing compatibility)

- Implement methods:
  - clone() -> LoanApplicationState: Deep copy using copy.deepcopy for safe parallel execution
  - to_dict() -> Dict[str, Any]: Convert state to dictionary using asdict
  - merge_from(other, overwrite_scalars=True): Merge another state or dict into this state
    - Lists are extended
    - Dicts are shallow merged
    - Scalars are overwritten if allowed and not empty
    - Unknown keys stored in metadata["extra"]

- Add LoanState alias for backward compatibility

Note: This is ONLY a data structure - NO business logic, NO orchestration logic
- All business logic lives in agents/ and nodes/
- All orchestration logic lives in graph.py and workflows/
"""

from __future__ import annotations

import copy
import sys
import types
import importlib.util
from dataclasses import dataclass, field, asdict, is_dataclass
from pathlib import Path
from typing import Any, Dict, List


@dataclass
class LoanApplicationState:
    """Shared state for the loan processing workflow."""

    application_id: str = ""
    applicant_name: str = ""
    applicant_email: str = ""
    timestamp: str = ""

    loan_amount: float = 0.0
    loan_purpose: str = ""
    loan_term_months: int = 0
    requested_interest_rate: float = 0.0

    applicant_age: int = 0
    employment_status: str = ""
    employment_duration_months: int = 0
    employer_name: str = ""

    annual_income: float = 0.0
    monthly_income: float = 0.0
    credit_score: int = 0
    existing_debts: List[Dict[str, Any]] = field(default_factory=list)
    monthly_debt_payments: float = 0.0
    assets: List[Dict[str, Any]] = field(default_factory=list)
    total_assets_value: float = 0.0

    collateral_type: str = ""
    collateral_value: float = 0.0
    collateral_details: Dict[str, Any] = field(default_factory=dict)

    identity_verified: bool = False
    income_documents_provided: bool = False
    address_verified: bool = False

    credit_analysis_results: List[Dict[str, Any]] = field(default_factory=list)
    income_verification_results: List[Dict[str, Any]] = field(default_factory=list)
    debt_to_income_results: List[Dict[str, Any]] = field(default_factory=list)
    collateral_evaluation_results: List[Dict[str, Any]] = field(default_factory=list)
    risk_assessment_results: List[Dict[str, Any]] = field(default_factory=list)

    credit_results: List[Dict[str, Any]] = field(default_factory=list)
    income_results: List[Dict[str, Any]] = field(default_factory=list)
    dti_results: List[Dict[str, Any]] = field(default_factory=list)
    collateral_results: List[Dict[str, Any]] = field(default_factory=list)
    risk_results: List[Dict[str, Any]] = field(default_factory=list)

    coordination_summary: Dict[str, Any] = field(default_factory=dict)

    decision: str = ""
    overall_risk_score: float = 0.0
    confidence_level: str = ""
    has_critical_issues: bool = False
    critical_reason: str = ""
    decision_metrics: Dict[str, Any] = field(default_factory=dict)

    approved_amount: float = 0.0
    approved_interest_rate: float = 0.0
    approved_term_months: int = 0
    conditions: List[str] = field(default_factory=list)
    monthly_payment: float = 0.0

    denial_reasons: List[str] = field(default_factory=list)
    improvement_suggestions: List[str] = field(default_factory=list)

    notifications_sent: List[Dict[str, Any]] = field(default_factory=list)
    error: str = ""
    workflow_complete: bool = False
    updated_at: str = ""

    metadata: Dict[str, Any] = field(default_factory=dict)
    application_data: Dict[str, Any] = field(default_factory=dict)

    def clone(self) -> "LoanApplicationState":
        """Deep copy the state for safe parallel execution."""
        return copy.deepcopy(self)

    def to_dict(self) -> Dict[str, Any]:
        """Convert the state to a dictionary."""
        return asdict(self) if is_dataclass(self) else dict(self)

    def merge_from(self, other: Any, overwrite_scalars: bool = True) -> None:
        """Merge another state or dict into this state."""
        if other is None:
            return

        if isinstance(other, LoanApplicationState):
            data = asdict(other)
        elif is_dataclass(other):
            data = asdict(other)
        elif isinstance(other, dict):
            data = other
        else:
            return

        for key, value in data.items():
            if hasattr(self, key):
                current = getattr(self, key)
                if isinstance(current, list):
                    if value:
                        current.extend(value)
                elif isinstance(current, dict):
                    if value:
                        current.update(value)
                else:
                    if overwrite_scalars and _has_value(value):
                        setattr(self, key, value)
            else:
                self.metadata.setdefault("extra", {})[key] = value


def _has_value(value: Any) -> bool:
    if value is None:
        return False
    if isinstance(value, str):
        return value != ""
    return True


LoanState = LoanApplicationState


def _ensure_workflows_alias() -> None:
    """Create a runtime alias for the workflows package."""
    if "workflows.loan_workflow" in sys.modules:
        return

    workflow_path = Path(__file__).resolve().parent / "workflow" / "loan_workflow.py"
    if not workflow_path.exists():
        return

    workflows_pkg = sys.modules.get("workflows")
    if workflows_pkg is None:
        workflows_pkg = types.ModuleType("workflows")
        workflows_pkg.__path__ = [str(workflow_path.parent)]
        sys.modules["workflows"] = workflows_pkg

    spec = importlib.util.spec_from_file_location("workflows.loan_workflow", workflow_path)
    if spec and spec.loader:
        module = importlib.util.module_from_spec(spec)
        sys.modules["workflows.loan_workflow"] = module
        spec.loader.exec_module(module)
        setattr(workflows_pkg, "loan_workflow", module)


_ensure_workflows_alias()
