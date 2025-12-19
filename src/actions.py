from __future__ import annotations

from typing import Any, Dict


def apply_expand(view_state: Dict[str, Any], idx_map: Dict[str, Dict[str, Any]], idx: str) -> Dict[str, Any]:
    """
    Apply expand(idx):
      - look up idx in idx_map
      - add target to view_state["expanded"] idempotently
      - return {"status":"ok"} or {"status":"error","error":"..."}
    """
    if idx not in idx_map:
        return {"status": "error", "error": f"Unknown idx: {idx}"}

    target = idx_map[idx]
    expanded = view_state.setdefault("expanded", [])
    if not isinstance(expanded, list):
        view_state["expanded"] = expanded = []

    # idempotent add based on dict equality
    if target not in expanded:
        expanded.append(target)

    return {"status": "ok"}
