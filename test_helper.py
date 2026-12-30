"""Quick checks that don't need the AI model. Run with:  python -m pytest"""

import helper
import next_steps

REPORT = "On May 4 a clerk emailed the payroll file to the wrong address."


def make_suggestion(**changes):
    values = {
        "evidence": "a clerk emailed the payroll file to the wrong address",
        "type": "error",
        "when_it_happened": "May 4",
        "how_many_affected": None,
        "how_it_was_found": None,
        "action_taken": None,
        "how_they_got_in": None,
    }
    return helper.Suggestion(**(values | changes))


def test_real_quote_is_accepted():
    assert helper.is_in_report("A clerk  emailed the payroll file", REPORT)


def test_invented_or_empty_quote_is_rejected():
    assert not helper.is_in_report("a hacker stole the file", REPORT)
    assert not helper.is_in_report(None, REPORT)
    assert not helper.is_in_report(" . ", REPORT)


def test_empty_and_invented_details_count_as_missing():
    suggestion = make_suggestion(how_many_affected="500 people")
    missing = helper.find_missing(suggestion, REPORT, "error")
    assert helper.DETAILS["when_it_happened"] not in missing
    assert helper.DETAILS["how_many_affected"] in missing
    assert helper.DETAILS["action_taken"] in missing


def test_attack_method_is_only_missing_for_attacks():
    method = helper.DETAILS["how_they_got_in"]
    assert method in helper.find_missing(make_suggestion(), REPORT, "hacking")
    assert method not in helper.find_missing(make_suggestion(), REPORT, "error")


def test_every_detail_has_a_box_in_the_form():
    assert all(field in helper.Suggestion.model_fields for field in helper.DETAILS)


def test_types_match_the_form():
    allowed = helper.Suggestion.model_json_schema()["properties"]["type"]["enum"]
    assert allowed == list(helper.TYPES)


def test_correction_is_saved_next_to_the_ai_answer(tmp_path):
    db = helper.open_database(tmp_path / "test.db")
    helper.save_review(db, "r1", REPORT, make_suggestion(type="hacking"), [], "error")
    assert db.execute("SELECT ai_type, final_type FROM reviews").fetchone() == ("hacking", "error")
    db.close()


def test_made_up_numbers_are_found():
    assert helper.find_new_numbers("On May 4, 300 people were affected.", REPORT) == ["300"]
    assert helper.find_new_numbers("It happened on May 4.", REPORT) == []


def test_every_type_has_next_steps():
    assert set(next_steps.NEXT_STEPS) == set(helper.TYPES)
