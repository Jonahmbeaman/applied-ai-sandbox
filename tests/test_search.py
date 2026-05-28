"""Tests for the note-search query parameter on the homepage."""


def _seed(app):
    app.notes.clear()
    app.notes.append({"title": "Grocery list", "body": "milk, eggs, bread"})
    app.notes.append({"title": "Workout plan", "body": "push, pull, legs"})
    app.notes.append({"title": "Reading", "body": "Finish chapter on databases"})


def test_search_matches_title(client, app):
    _seed(app)
    r = client.get("/?q=grocery")
    body = r.data.decode()
    assert "Grocery list" in body
    assert "Workout plan" not in body


def test_search_matches_body(client, app):
    _seed(app)
    r = client.get("/?q=eggs")
    body = r.data.decode()
    assert "Grocery list" in body
    assert "Workout plan" not in body


def test_search_is_case_insensitive(client, app):
    _seed(app)
    r = client.get("/?q=WORKOUT")
    body = r.data.decode()
    assert "Workout plan" in body


def test_empty_query_shows_all(client, app):
    _seed(app)
    r = client.get("/?q=")
    body = r.data.decode()
    assert "Grocery list" in body
    assert "Workout plan" in body
    assert "Reading" in body


def test_unmatched_query_shows_no_notes(client, app):
    _seed(app)
    r = client.get("/?q=zzznomatchzzz")
    body = r.data.decode()
    assert "Grocery list" not in body
    assert "Workout plan" not in body


def test_search_input_preserves_query(client, app):
    _seed(app)
    r = client.get("/?q=grocery")
    body = r.data.decode()
    assert 'value="grocery"' in body
