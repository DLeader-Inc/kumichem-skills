from __future__ import annotations
import copy, hashlib, json, math, re
from pathlib import Path
from typing import Any
def numeric(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f'{name} must be a finite number')
    return float(value)
