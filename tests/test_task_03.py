"""Acceptance tests for TASK 03 — tags on notes + filter bar.

Don't edit these to make them pass. Change app.py / templates instead.
"""
from app import parse_tags


# --- parse_tags unit tests ---

def test_parse_tags_empty_string():
    assert parse_tags("") == []


def test_parse_tags_none_safe():
    assert parse_tags(None) == []


def test_parse_tags_single():
    assert parse_tags("work") == ["work"]


def test_parse_tags_multiple():
    assert parse_tags("work, urgent") == ["work", "urgent"]


def test_parse_tags_lowercases():
    assert parse_tags("Work, URGENT") == ["work", "urgent"]


def test_parse_tags_strips_whitespace():
    assert parse_tags("  work  ,  urgent  ") == ["work", "urgent"]


def test_parse_tags_drops_empty_pieces():
    assert parse_tags(",  ,work,,") == ["work"]


def test_parse_tags_dedupes_case_insensitively():
    assert parse_tags("work, WORK, Work") == ["work"]


def test_parse_tags_preserves_first_seen_order():
    assert parse_tags("urgent, work, urgent") == ["urgent", "work"]


# --- POST /notes/new with and without tags ---

def test_post_with_tags_stores_them(client, app):
    r = client.post(
        "/notes/new",
        data={"title": "T", "body": "B", "tags": "work, urgent"},
    )
    assert r.status_code in (302, 303)
    assert app.notes[-1]["tags"] == ["work", "urgent"]


def test_post_without_tags_stores_empty_list(client, app):
    r = client.post(
        "/notes/new",
        data={"title": "T", "body": "B"},
    )
    assert r.status_code in (302, 303)
    assert app.notes[-1]["tags"] == []


def test_post_with_messy_tags_normalizes(client, app):
    r = client.post(
        "/notes/new",
        data={"title": "T", "body": "B", "tags": "  Work, WORK , urgent ,"},
    )
    assert r.status_code in (302, 303)
    assert app.notes[-1]["tags"] == ["work", "urgent"]


# --- GET / rendering: chips ---

def test_homepage_renders_chips_for_tagged_note(client, app):
    app.notes.append({"title": "T", "body": "B", "tags": ["work"]})
    r = client.get("/")
    body = r.data.decode()
    assert 'class="chips"' in body
    assert 'class="chip"' in body
    assert "work" in body


def test_homepage_no_chip_block_for_untagged_note(client, app):
    app.notes.append({"title": "T", "body": "B", "tags": []})
    r = client.get("/")
    body = r.data.decode()
    assert 'class="chips"' not in body


# --- GET / rendering: filter bar ---

def test_filter_bar_lists_all_distinct_tags(client, app):
    app.notes.append({"title": "A", "body": "x", "tags": ["work"]})
    app.notes.append({"title": "B", "body": "y", "tags": ["personal"]})
    app.notes.append({"title": "C", "body": "z", "tags": ["work", "urgent"]})
    r = client.get("/")
    body = r.data.decode()
    assert "?tag=work" in body
    assert "?tag=personal" in body
    assert "?tag=urgent" in body
    assert "All" in body


def test_filter_bar_hidden_when_no_tags_anywhere(client, app):
    app.notes.append({"title": "T", "body": "B", "tags": []})
    r = client.get("/")
    body = r.data.decode()
    assert 'class="filter-bar"' not in body


# --- GET /?tag=X filter behavior ---

def test_filter_by_tag_returns_only_matching(client, app):
    app.notes.append({"title": "WorkNote", "body": "x", "tags": ["work"]})
    app.notes.append({"title": "HomeNote", "body": "y", "tags": ["personal"]})
    r = client.get("/?tag=work")
    body = r.data.decode()
    assert "WorkNote" in body
    assert "HomeNote" not in body


def test_filter_by_tag_works_with_multitagged_notes(client, app):
    app.notes.append({"title": "Multi", "body": "x", "tags": ["work", "urgent"]})
    app.notes.append({"title": "Solo", "body": "y", "tags": ["personal"]})
    r = client.get("/?tag=urgent")
    body = r.data.decode()
    assert "Multi" in body
    assert "Solo" not in body


def test_filter_by_unknown_tag_returns_empty(client, app):
    app.notes.append({"title": "OnlyNote", "body": "x", "tags": ["work"]})
    r = client.get("/?tag=nonexistent")
    body = r.data.decode()
    assert "OnlyNote" not in body
    assert "No notes" in body


def test_filter_bar_marks_active_tag(client, app):
    app.notes.append({"title": "T", "body": "B", "tags": ["work"]})
    r = client.get("/?tag=work")
    body = r.data.decode()
    assert "chip active" in body or 'class="chip active"' in body
