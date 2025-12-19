from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Tuple

from src.store import load_run, save_view_state
from src.render import render_prompt
from src.actions import apply_expand


def load_golden(run_dir: Path, name: str) -> str:
    p = run_dir / "goldens" / name
    return p.read_text(encoding="utf-8")


def find_first_idx(idx_map: Dict[str, Dict[str, Any]], kind: str) -> str:
    for idx, target in idx_map.items():
        if target.get("kind") == kind:
            return idx
    raise AssertionError(f"No idx found for kind={kind}. idx_map keys={list(idx_map.keys())}")


def run_dir(name: str) -> Path:
    return Path(__file__).resolve().parents[1] / "data" / "runs" / name
