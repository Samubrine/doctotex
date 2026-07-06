from __future__ import annotations

import os
from dataclasses import dataclass, field

import yaml

VALID_MODES = {"auto", "co-pilot", "step-by-step"}


@dataclass
class DoctotexConfig:
    model: str = "claude-3-5-sonnet-20241022"
    template: str = "article"
    mode: str = "auto"
    context: str = ""
    output_dir: str = "output/"

    def __post_init__(self) -> None:
        if self.mode not in VALID_MODES:
            raise ValueError(
                f"Invalid mode '{self.mode}'. Must be one of: {sorted(VALID_MODES)}"
            )


def load_config(path: str | None = None) -> DoctotexConfig:
    """Load DoctotexConfig from a YAML file if *path* is provided and exists.

    Unknown keys in the YAML file are ignored so that future config fields do
    not break older code.  Missing keys fall back to the dataclass defaults.
    """
    if path is None or not os.path.exists(path):
        return DoctotexConfig()

    with open(path, encoding="utf-8") as fh:
        data = yaml.safe_load(fh) or {}

    known_fields = {f.name for f in DoctotexConfig.__dataclass_fields__.values()}  # type: ignore[attr-defined]
    filtered = {k: v for k, v in data.items() if k in known_fields}
    return DoctotexConfig(**filtered)
