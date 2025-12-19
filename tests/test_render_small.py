from __future__ import annotations

from tests.common import load_golden, find_first_idx, run_dir
from src.store import load_run, save_view_state
from src.render import render_prompt
from src.actions import apply_expand


def test_run_small_end_to_end(tmp_path):
    rd = run_dir("run_small")
    data = load_run(rd)
    history = data["history"]
    view_state = data["view_state"]

    # 1) initial render
    text0, idx0 = render_prompt(history, view_state, current_user_input="Hello")
    assert text0 == load_golden(rd, "folded_initial.txt")

    # 2) expand omitted turn_range
    tr_idx = find_first_idx(idx0, "turn_range")
    res = apply_expand(view_state, idx0, tr_idx)
    assert res["status"] == "ok"
    save_view_state(rd, view_state)

    text1, idx1 = render_prompt(history, view_state, current_user_input="Hello")
    assert text1 == load_golden(rd, "after_expand_turn_range.txt")

    # 3) expand a message
    msg_idx = find_first_idx(idx1, "message")
    res2 = apply_expand(view_state, idx1, msg_idx)
    assert res2["status"] == "ok"
    save_view_state(rd, view_state)

    text2, idx2 = render_prompt(history, view_state, current_user_input="Hello")
    assert text2 == load_golden(rd, "after_expand_message.txt")


def test_run_small_unknown_idx():
    rd = run_dir("run_small")
    data = load_run(rd)
    history = data["history"]
    view_state = {"expanded": []}

    text0, idx0 = render_prompt(history, view_state, current_user_input="Hello")
    res = apply_expand(view_state, idx0, "IDX-999")
    assert res["status"] == "error"
    assert "Unknown idx" in res["error"]
