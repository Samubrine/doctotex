from dataclasses import dataclass, field
from typing import Dict, Optional


@dataclass
class TranslationState:
    citations: Dict[str, str] = field(default_factory=dict)
    labels: Dict[str, str] = field(default_factory=dict)
    heading_level: int = 0
    document_context: Optional[str] = None
    image_placeholders: Dict[str, str] = field(default_factory=dict)
    chunk_index: int = 0

    def add_citation(self, key: str, value: str) -> None:
        self.citations[key] = value

    def add_image_placeholder(self, image_id: str, path: str) -> None:
        self.image_placeholders[image_id] = path
