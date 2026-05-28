# Task 03 — Tags + filter bar

## Goal
Add a "tags" feature so each note can carry zero or more free-text tags,
shown as chips next to its title, with a filter bar at the top of the
notes list that filters to notes carrying that tag. Storage stays
in-memory — tags are a new key on the note dict, not a separate model.

## Acceptance criteria
- A `parse_tags(raw: str) -> list[str]` helper at module level in
  `app.py` splits on comma, strips whitespace, lowercases, drops empties,
  and dedupes preserving first-seen order.
- POSTing `/notes/new` with `tags="work, urgent"` results in
  `app.notes[-1]["tags"] == ["work", "urgent"]`.
- POSTing without a `tags` field results in `app.notes[-1]["tags"] == []`.
- The homepage `/` renders each note's tags as `<span class="chip">…</span>`
  elements inside a `class="chips"` block; untagged notes render no
  chip block.
- The homepage `/` shows a filter bar (`class="filter-bar"`) above the
  note list with "All" plus one chip-link per distinct tag in use; the
  bar is hidden when no notes carry any tag.
- `GET /?tag=work` filters the rendered list to notes whose `tags`
  contain `"work"`. `GET /?tag=missing` renders no notes.
- All tests in `tests/test_task_03.py` pass.

## Files you'll likely touch
- `app.py` — `parse_tags()` helper, `new_note()` POST handler, `home()` view.
- `templates/new_note.html` — tags input field.
- `templates/home.html` — filter bar, per-note chips, inline CSS.

## Suggested workflow with Claude
1. `Read tasks/TASK_03.md and tests/test_task_03.py. Plan first.`
2. Confirm Claude understands the parse rules (lowercase + strip + dedupe + drop empties).
3. Implement, then `.venv/bin/python -m pytest tests/test_task_03.py -v`.
4. Once green: full `pytest` to make sure no other tests changed state.

## Hints
- Tags storage shape: a new `"tags"` key on the existing note dict,
  value is a list of lowercased strings. Use `.get("tags", [])` on the
  read path so older test fixtures that seed notes without a `tags`
  key still work.
- Filter URL: `?tag=<name>` query string on `/`. "All" is just `/`
  with no param.
- Don't pre-empt TASK 01 — the tags `<input>` renders empty on GET.
- Don't cache the distinct-tag set. N is tiny — recompute each request.
