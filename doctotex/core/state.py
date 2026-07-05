from dataclasses import dataclass, field
from typing import Dict


@dataclass
class TranslationState:
    citations: Dict[str, str] = field(default_factory=dict)
    labels: Dict[str, str] = field(default_factory=dict)
    heading_level: int = 0

    def add_citation(self, key: str, value: str) -> None:
        self.citations[key] = value
