"""Click through the screen with a pretend AI model. Run with:  python -m pytest"""

import pytest
from streamlit.testing.v1 import AppTest

import helper

REPORT = "On May 4 a <b>clerk</b> emailed the payroll\nfile to the wrong address. It cost $5 and *more*."


@pytest.fixture
def app(tmp_path, monkeypatch):
    suggestion = helper.Suggestion(
        evidence="emailed the payroll file to the wrong address",
        type="hacking",
        when_it_happened="May 4",
        how_many_affected=None,
        how_it_was_found=None,
        action_taken=None,
        how_they_got_in=None,
    )
    open_database = helper.open_database
    monkeypatch.setattr(helper, "ask_model", lambda report: suggestion)
    monkeypatch.setattr(helper, "write_summary", lambda report, missing: "A file went to 300 people.")
    monkeypatch.setattr(helper, "open_database", lambda: open_database(tmp_path / "test.db"))
    app = AppTest.from_file("app.py").run()
    app.text_area(key="report_box").set_value(REPORT).run()
    app.database = lambda: open_database(tmp_path / "test.db")
    return app


def click(app, label):
    next(button for button in app.button if button.label == label).click().run()
    assert not app.exception


def test_correcting_the_ai_saves_both_answers(app):
    click(app, "Check report")
    assert "hacking" in [heading.value for heading in app.subheader][1]
    assert app.database().execute("SELECT COUNT(*) FROM reviews").fetchone() == (0,)  # nothing saved yet

    app.selectbox[0].select("error").run()
    click(app, "Save correction")
    saved = app.database().execute("SELECT report_id, ai_type, final_type, missing FROM reviews").fetchall()
    assert [row[:3] for row in saved] == [("pasted", "hacking", "error")]
    assert "attacker" not in saved[0][3]  # nobody attacked, so it isn't missing
    assert "recall the email" in app.checkbox[0].label
    assert any("300" in warning.value for warning in app.warning)  # a number the AI made up


def test_a_new_report_clears_the_old_answer(app):
    click(app, "Check report")
    click(app, "Approve")
    click(app, "Use a sample")
    assert not app.checkbox and not app.selectbox


def test_evidence_is_marked_and_report_code_is_harmless(app):
    click(app, "Check report")
    page = next(item for item in app.get("html"))
    text = page.proto.body
    assert "<mark>emailed the payroll\nfile to the wrong address</mark>" in text
    assert "&lt;b&gt;clerk" in text


def test_empty_report_gives_a_hint(app):
    app.text_area(key="report_box").set_value("  ").run()
    click(app, "Check report")
    assert "Paste a report first" in app.warning[0].value
