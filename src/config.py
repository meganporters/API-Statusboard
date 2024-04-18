from __future__ import annotations

import json
from dataclasses import dataclass
from typing import List


@dataclass
class Settings:
    endpoints: List[dict]


def load_settings(path: str) -> Settings:
    with open(path) as f:
        data = json.load(f)
    return Settings(endpoints=data.get("endpoints", []))
