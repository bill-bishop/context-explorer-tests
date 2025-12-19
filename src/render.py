from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

from .folding import fold_string_message, pick_display_messages_for_turn


Target = Dict[str, Any]


@dataclass
class RenderResult:
    prompt_text: str
    idx_map: Dict[str, Target]


def _expanded_turns(view_state: Dict[str, Any]) -> set[int]:
    turns: set[int] = set()
    for item in view_state.get("expanded", []):
        if not isinstance(item, dict):
            continue
        if item.get("kind") == "turn_range":
            start = item.get("start")
            end = item.get("end")
            if isinstance(start, int) and isinstance(end, int):
                for t in range(start, end + 1):
                    turns.add(t)
    return turns


def _is_message_expanded(view_state: Dict[str, Any], turn_idx: int, msg_idx: int) -> bool:
    for item in view_state.get("expanded", []):
        if not isinstance(item, dict):
            continue
        if item.get("kind") == "message" and item.get("turn") == turn_idx and item.get("msg") == msg_idx:
            return True
    return False


def render_prompt(
    run_history: Dict[str, Any],
    view_state: Dict[str, Any],
    current_user_input: str,
) -> Tuple[str, Dict[str, Target]]:
    """
    Render the full prompt (chat history + current turn).
    Returns (prompt_text, idx_map). idx_map IDs are deterministic for a given view_state and history.
    """
    turns: List[List[Dict[str, Any]]] = run_history.get("turns", [])
    total_turns = len(turns)
    idx_map: Dict[str, Target] = {}
    idx_counter = 0

    def next_idx(target: Target) -> str:
        nonlocal idx_counter
        idx_counter += 1
        idx = f"IDX-{idx_counter}"
        idx_map[idx] = target
        return idx

    # If there are no turns yet, history section is empty.
    header_lines: List[str] = ["=========", "# Chat history:"]
    blocks: List[str] = []

    if total_turns > 0:
        prev_idx = total_turns - 1
        expanded_turns = _expanded_turns(view_state)
        # Only turns before prev_idx are candidates for omission/expansion
        visible_before_prev = set(t for t in expanded_turns if 0 <= t < prev_idx)

        i = 0
        while i < prev_idx:
            if i in visible_before_prev:
                # Render this visible turn
                blocks.append(_render_turn_block(
                    turns=turns,
                    view_state=view_state,
                    turn_idx=i,
                    label=f"Turn #{i+1}",
                    next_idx=next_idx,
                ))
                i += 1
            else:
                # Omit a consecutive range until next visible or end
                start = i
                j = i
                while j < prev_idx and j not in visible_before_prev:
                    j += 1
                end = j - 1
                omitted_n = end - start + 1
                idx = next_idx({"kind": "turn_range", "start": start, "end": end})
                blocks.append(f"[ ... {omitted_n} turns omitted, `expand({idx})` to View ... ]")
                i = j

        # Render Previous Turn (most recent in stored history)
        blocks.append(_render_turn_block(
            turns=turns,
            view_state=view_state,
            turn_idx=prev_idx,
            label=f"Previous Turn #{prev_idx+1}",
            next_idx=next_idx,
        ))

    # Current turn (always fully shown)
    footer_lines: List[str] = [
        "Current Turn:",
        f"User: {current_user_input}",
        "=========",
    ]

    # Assemble with blank lines between blocks
    out_parts: List[str] = []
    out_parts.extend(header_lines)
    if blocks:
        out_parts.append("")  # blank line after header
        out_parts.extend(_interleave_with_blank_lines(blocks))
        out_parts.append("")  # blank line before current turn
    out_parts.extend(footer_lines)
    prompt_text = "\n".join(out_parts)
    return prompt_text, idx_map


def _interleave_with_blank_lines(blocks: List[str]) -> List[str]:
    out: List[str] = []
    for b_i, b in enumerate(blocks):
        out.append(b)
        if b_i != len(blocks) - 1:
            out.append("")  # blank line between blocks
    return out


def _render_turn_block(
    turns: List[List[Dict[str, Any]]],
    view_state: Dict[str, Any],
    turn_idx: int,
    label: str,
    next_idx,
) -> str:
    turn = turns[turn_idx]
    user_i, assistant_i = pick_display_messages_for_turn(turn)

    lines: List[str] = [f"## {label}:"]
    if user_i is not None:
        msg = turn[user_i]
        content = msg.get("content")
        if isinstance(content, str):
            lines.extend(_render_role_message(
                role="User",
                content=content,
                view_state=view_state,
                turn_idx=turn_idx,
                msg_idx=user_i,
                next_idx=next_idx,
            ))
    if assistant_i is not None:
        msg = turn[assistant_i]
        content = msg.get("content")
        if isinstance(content, str):
            lines.extend(_render_role_message(
                role="Assistant",
                content=content,
                view_state=view_state,
                turn_idx=turn_idx,
                msg_idx=assistant_i,
                next_idx=next_idx,
            ))
    return "\n".join(lines)


def _render_role_message(
    role: str,
    content: str,
    view_state: Dict[str, Any],
    turn_idx: int,
    msg_idx: int,
    next_idx,
) -> List[str]:
    """
    Return lines for:
      Role: <content> (possibly multi-line if expanded)
    """
    if _is_message_expanded(view_state, turn_idx, msg_idx):
        # Full multi-line content
        msg_lines = content.split("\n")
        if not msg_lines:
            return [f"{role}: "]
        out = [f"{role}: {msg_lines[0]}"]
        out.extend(msg_lines[1:])  # no prefix on subsequent lines (matches typical transcript style)
        return out

    # Not expanded: fold by lines if needed
    msg_lines = content.split("\n")
    if len(msg_lines) <= 2:
        if len(msg_lines) == 1:
            return [f"{role}: {msg_lines[0]}"]
        else:
            return [f"{role}: {msg_lines[0]}", msg_lines[1]]

    # Folded marker
    idx = next_idx({"kind": "message", "turn": turn_idx, "msg": msg_idx})
    folded, _omitted = fold_string_message(content, idx)
    return [f"{role}: {folded}"]
