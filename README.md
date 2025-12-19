# Interactive Context Folding MVP

This is a minimal, deterministic implementation of:

- A stored run history (`history.json`) → a deterministic, multi-nested folded prompt
- `expand()` that updates only `view_state.json` (no history mutation)
- Folding/unfolding in two stages:
  - fieldwise (within a turn) by lines
  - turnwise (which turns are displayed vs omitted)
- Tool-call records stored in history but ignored in prompt extraction (MVP behavior)
- Static run fixtures + pytest goldens

## Install

```bash
python -m venv .venv
# activate your venv
pip install -r requirements.txt
```

## Run tests

```bash
pytest -q
```

## Key modules

- `src/store.py`   – load/save run history + view state
- `src/folding.py` – fold message text; pick display messages for a turn
- `src/render.py`  – render_prompt() → (prompt_text, idx_map) with deterministic IDX assignment
- `src/actions.py` – apply_expand() updates view_state based on idx_map lookup

