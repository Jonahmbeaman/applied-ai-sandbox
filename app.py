"""Tiny Flask app — applied-ai-sandbox.

Each task in tasks/ asks you to add or fix one piece. The tests in tests/
describe exactly what "done" means.
"""
from __future__ import annotations

from flask import Flask, render_template, request, redirect, url_for


def parse_tags(raw: str) -> list[str]:
    """Comma-separated string -> normalized, deduped, lowercase tag list."""
    seen: list[str] = []
    for piece in (raw or "").split(","):
        t = piece.strip().lower()
        if t and t not in seen:
            seen.append(t)
    return seen


def create_app() -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "sandbox-not-a-real-secret"

    # In-memory store for the sandbox. Resets on every restart, which is
    # fine for practice. Real apps use a database.
    app.notes: list[dict] = []  # type: ignore[attr-defined]

    @app.route("/")
    def home():
        active_tag = request.args.get("tag")
        all_tags = sorted({t for n in app.notes for t in n.get("tags", [])})
        if active_tag:
            visible = [n for n in app.notes if active_tag in n.get("tags", [])]
        else:
            visible = app.notes
        return render_template(
            "home.html",
            notes=visible,
            all_tags=all_tags,
            active_tag=active_tag,
        )

    @app.route("/notes/new", methods=["GET", "POST"])
    def new_note():
        if request.method == "POST":
            title = (request.form.get("title") or "").strip()
            body = (request.form.get("body") or "").strip()
            tags = parse_tags(request.form.get("tags", ""))
            # TASK 01 will add validation here.
            app.notes.append({"title": title, "body": body, "tags": tags})
            return redirect(url_for("home"))
        return render_template("new_note.html")

    # TASK 02 will add a /notes/<idx>/delete route here.

    return app


if __name__ == "__main__":
    create_app().run(debug=True, port=5000)
