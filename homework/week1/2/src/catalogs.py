"""The two staff catalogues as LangChain-bindable tool schemas. Provided: do not edit.

`ambiguous` is the deliberately vague catalogue. `precise` is the staff rewrite that produced the
`precise` recordings. Your own contracts live in src/contracts.py and src/tools.py.
"""

from __future__ import annotations

import json
from pathlib import Path

from .config import DATA


def load_catalog(variant: str, data_dir: Path = DATA) -> list[dict]:
    """OpenAI-style function specs: [{"type": "function", "function": {name, description, parameters}}]."""
    data = json.loads((data_dir / "catalogs" / f"{variant}.json").read_text(encoding="utf-8"))
    return [{"type": "function", "function": tool} for tool in data["tools"]]
