from dataclasses import dataclass, field
from typing import Dict, List

@dataclass
class ConferenceTemplate:
    name: str
    description: str
    packages: List[str] = field(default_factory=list)
    preamble: str = ""

TEMPLATE_REGISTRY: Dict[str, ConferenceTemplate] = {
    "article": ConferenceTemplate(
        name="article",
        description="Standard LaTeX article class",
        packages=["booktabs", "amsmath", "graphicx", "hyperref"],
        preamble="\\documentclass{article}\n"
    ),
    "neurips": ConferenceTemplate(
        name="neurips",
        description="NeurIPS conference format",
        packages=["booktabs", "amsmath", "graphicx", "hyperref"],
        preamble="\\documentclass{article}\n\\usepackage[preprint]{neurips_2026}\n"
    ),
    "iclr": ConferenceTemplate(
        name="iclr",
        description="ICLR conference format",
        packages=["booktabs", "amsmath", "graphicx", "hyperref", "iclr2026_conference,times"],
        preamble="\\documentclass{article}\n"
    ),
}

def get_template(name: str) -> ConferenceTemplate:
    if name not in TEMPLATE_REGISTRY:
        raise ValueError(f"Unknown template: '{name}'. Available: {', '.join(TEMPLATE_REGISTRY.keys())}")
    return TEMPLATE_REGISTRY[name]
