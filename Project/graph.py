"""
Loan Processing Graph

TODO: Implement custom graph execution engine for parallel multi-agent loan processing
- Import required modules: logging, typing, ThreadPoolExecutor, as_completed
- Import LoanApplicationState from state module
- Define NodeFunc type alias as Callable[[LoanApplicationState], LoanApplicationState]

- Create LoanProcessingGraph class:
  - Initialize with:
    - stages: List[List[NodeFunc]] - List of stages, each stage contains list of node functions
    - max_workers: int - Maximum number of parallel workers (default: 5)
    - raise_on_error: bool - Whether to raise exceptions or continue on error (default: False)

  - Implement run(initial_state: LoanApplicationState) method:
    - Clone initial state for safe execution
    - Iterate through each stage
    - For single-node stages: execute sequentially using _execute_sequential
    - For multi-node stages: execute in parallel using _execute_parallel
    - Check for critical errors and raise if raise_on_error is True
    - Log stage completion
    - Return final state after all stages complete

  - Implement _execute_sequential(nodes, state) method:
    - Execute nodes one by one in order
    - Pass state from one node to next
    - Handle errors: log and optionally raise or set state.error
    - Return updated state

  - Implement _execute_parallel(nodes, state) method:
    - Clone base state for each parallel node
    - Use ThreadPoolExecutor with max_workers
    - Submit all nodes to executor with cloned states
    - Collect results as they complete using as_completed
    - Handle errors: log and create error state or raise
    - Merge all results back into base state using state.merge_from()
    - Return merged state

- Add LoanGraph alias for backward compatibility
"""

from __future__ import annotations

import logging
from typing import Callable, List
from concurrent.futures import ThreadPoolExecutor, as_completed

from state import LoanApplicationState

logger = logging.getLogger("graph.loan")
NodeFunc = Callable[[LoanApplicationState], LoanApplicationState]


class LoanProcessingGraph:
    """Execution engine for loan processing workflow."""

    def __init__(
        self,
        stages: List[List[NodeFunc]],
        max_workers: int = 5,
        raise_on_error: bool = False,
    ):
        self.stages = stages
        self.max_workers = max_workers
        self.raise_on_error = raise_on_error

    def run(self, initial_state: LoanApplicationState) -> LoanApplicationState:
        """Execute the workflow stages."""
        state = initial_state.clone()
        for stage_index, stage in enumerate(self.stages, start=1):
            if len(stage) == 1:
                state = self._execute_sequential(stage, state)
            else:
                state = self._execute_parallel(stage, state)

            if state.error and self.raise_on_error:
                raise RuntimeError(state.error)

            logger.info("Stage %s complete", stage_index)
        return state

    def _execute_sequential(self, nodes: List[NodeFunc], state: LoanApplicationState) -> LoanApplicationState:
        current_state = state
        for node in nodes:
            try:
                current_state = node(current_state)
            except Exception as exc:
                logger.error("Sequential node error: %s", str(exc))
                current_state.error = str(exc)
                if self.raise_on_error:
                    raise
        return current_state

    def _execute_parallel(self, nodes: List[NodeFunc], state: LoanApplicationState) -> LoanApplicationState:
        base_state = state.clone()
        results: List[LoanApplicationState] = []
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = {executor.submit(node, state.clone()): node for node in nodes}
            for future in as_completed(futures):
                try:
                    result = future.result()
                    results.append(result)
                except Exception as exc:
                    logger.error("Parallel node error: %s", str(exc))
                    error_state = state.clone()
                    error_state.error = str(exc)
                    results.append(error_state)
                    if self.raise_on_error:
                        raise

        for result in results:
            base_state.merge_from(result, overwrite_scalars=True)

        return base_state


LoanGraph = LoanProcessingGraph
