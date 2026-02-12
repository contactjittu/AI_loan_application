"""
Loan Processing Workflow Builder

TODO: Implement multi-stage loan application processing workflow with parallel execution
- Create build_loan_processing_workflow function accepting max_workers parameter
- Import all node functions from nodes module:
  - input_validation_node
  - credit_analysis_node
  - income_verification_node
  - dti_calculation_node
  - collateral_evaluation_node
  - risk_assessment_node
  - coordination_node
  - decision_finalization_node
  - notification_node
- Define workflow stages as List[List[NodeFunc]]:
  - Stage 1 (Sequential): [input_validation_node] - Validate and enrich application data
  - Stage 2 (Parallel): [credit_analysis_node, income_verification_node, dti_calculation_node, collateral_evaluation_node, risk_assessment_node] - Run 5 agents in parallel
  - Stage 3 (Sequential): [coordination_node] - Aggregate results and make final decision
  - Stage 4 (Sequential): [decision_finalization_node] - Prepare approval/denial details
  - Stage 5 (Sequential): [notification_node] - Send email notification
- Create LoanProcessingGraph instance with stages, max_workers, and raise_on_error=False
- Log workflow build completion with stage count and parallel agent count
- Return configured LoanProcessingGraph ready to execute
- Add build_loan_workflow alias for backward compatibility
"""

from __future__ import annotations

import logging
from typing import List, Callable

from graph import LoanProcessingGraph
from state import LoanApplicationState
from nodes import (
    input_validation_node,
    credit_analysis_node,
    income_verification_node,
    dti_calculation_node,
    collateral_evaluation_node,
    risk_assessment_node,
    coordination_node,
    decision_finalization_node,
    notification_node,
)

logger = logging.getLogger("workflow.loan")
NodeFunc = Callable[[LoanApplicationState], LoanApplicationState]


def build_loan_processing_workflow(max_workers: int = 5) -> LoanProcessingGraph:
    """Build the multi-stage workflow for loan processing."""
    stages: List[List[NodeFunc]] = [
        [input_validation_node],
        [
            credit_analysis_node,
            income_verification_node,
            dti_calculation_node,
            collateral_evaluation_node,
            risk_assessment_node,
        ],
        [coordination_node],
        [decision_finalization_node],
        [notification_node],
    ]

    graph = LoanProcessingGraph(stages=stages, max_workers=max_workers, raise_on_error=False)
    logger.info("Workflow built: stages=%s parallel_nodes=%s", len(stages), len(stages[1]))
    return graph


def build_loan_workflow(max_workers: int = 5) -> LoanProcessingGraph:
    """Backward compatible workflow builder alias."""
    return build_loan_processing_workflow(max_workers=max_workers)
