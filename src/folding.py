from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple


def is_string_message(msg: Dict[str, Any]) -> bool:
    return isinstance(msg.get("content"), str)


def split_lines(s: str) -> List[str]:
    # Keep empty lines if any; standard splitlines keeps them when keepends=False.
    return s.split("\n")


def fold_string_message(
    content: str,
    idx: str,
) -> Tuple[str, Optional[int]]:
    """
    Fold by lines.
    - if <=2 lines: return full content, omitted_lines=None
    - else: return "First [ ... X lines omitted, `expand(IDX-k)` to View ... ] last"
    """
    lines = split_lines(content)
    if len(lines) <= 2:
        return content, None
    omitted = len(lines) - 2
    folded = f"{lines[0]} [ ... {omitted} lines omitted, `expand({idx})` to View ... ] {lines[-1]}"
    return folded, omitted


def pick_display_messages_for_turn(turn: List[Dict[str, Any]]) -> Tuple[Optional[int], Optional[int]]:
    """
    For a turn, pick:
      - the first user message with string content
      - the last assistant message with string content
    Tool objects (content as dict) are ignored for extraction.
    Returns indices into the turn list (msg indices), or (None, None) if missing.
    """
    user_idx: Optional[int] = None
    for i, msg in enumerate(turn):
        if msg.get("type") == "user" and isinstance(msg.get("content"), str):
            user_idx = i
            break

    assistant_idx: Optional[int] = None
    for i in range(len(turn) - 1, -1, -1):
        msg = turn[i]
        if msg.get("type") == "assistant" and isinstance(msg.get("content"), str):
            assistant_idx = i
            break

    return user_idx, assistant_idx
