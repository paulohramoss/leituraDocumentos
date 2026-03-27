from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass
class RuleViolation:
    rule_name: str
    severity: str  # info | pendencia | alerta | critico
    category: str
    message: str


class BaseRule(ABC):
    @abstractmethod
    def evaluate(self, context: dict[str, Any]) -> list[RuleViolation]:
        """Evaluate the rule against the given context.

        Args:
            context: A dict containing process, documents, extracted_fields, etc.

        Returns:
            A list of RuleViolation objects (empty list means rule passed).
        """
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """Unique identifier for this rule."""
        pass
