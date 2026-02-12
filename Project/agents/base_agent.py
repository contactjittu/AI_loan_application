"""
Base Agent Class

TODO: Implement abstract base class for all agents in the system
- Create BaseAgent class with common functionality
- Add logging functionality with agent name prefix
- Implement abstract analyze() method to be overridden by subclasses
- Provide name and logger attributes for all agent instances
"""

from __future__ import annotations

import logging
from typing import Any


class BaseAgent:
    """Common base class for all agent coordinators."""

    def __init__(self, name: str):
        self.name = name
        self.logger = logging.getLogger(f"agent.{name}")

    def analyze(self, *args: Any, **kwargs: Any) -> Any:
        """Analyze input data and return results."""
        raise NotImplementedError("Subclasses must implement analyze().")
