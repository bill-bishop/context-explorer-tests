from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write("\n")


def load_run(run_dir: Path) -> Dict[str, Any]:
    """Load history + view_state for a run directory."""
    history_path = run_dir / "history.json"
    view_state_path = run_dir / "view_state.json"
    history = load_json(history_path)
    view_state = load_json(view_state_path)
    if "turns" not in history or not isinstance(history["turns"], list):
        raise ValueError(f"Invalid history.json at {history_path}")
    if "expanded" not in view_state or not isinstance(view_state["expanded"], list):
        raise ValueError(f"Invalid view_state.json at {view_state_path}")
    return {"history": history, "view_state": view_state}


def save_view_state(run_dir: Path, view_state: Dict[str, Any]) -> None:
    save_json(run_dir / "view_state.json", view_state)
