"""Measure the helper on reports it has never seen.

For each report in data/test_set.csv, compare three things:
the type people chose, the AI's type, and a simple keyword search.

Run it with:  python score.py
It saves after every report, so you can stop it and carry on later.
To test again from scratch, delete data/test_results.csv first.
"""

import csv
import json
from collections import Counter
from pathlib import Path
from urllib.request import urlopen

import helper

TEST_SET = Path("data/test_set.csv")
RESULTS = Path("data/test_results.csv")
CACHE = Path("data/downloaded")  # the report texts, kept on this computer only

# One fixed version of the VCDB data, so everyone tests on the same text.
VCDB = "https://raw.githubusercontent.com/vz-risk/vcdb/2c5d47e91c646725835bc9f7bec5b810627561ad/"

# The simple method the AI has to beat. Written before the test was run.
KEYWORDS = {
    "hacking": ["hack", "attacker", "unauthorized access", "unauthorized party", "breached", "exploit", "vulnerability"],
    "malware": ["malware", "ransomware", "virus", "keylogger", "trojan", "encrypted by", "infected"],
    "social": ["phishing", "impersonat", "scam", "tricked", "posing as", "pretend", "fake email", "fraudulent email"],
    "misuse": ["employee accessed", "former employee", "insider", "without authorization", "snoop", "fired", "abused"],
    "physical": ["stolen", "theft", "skimm", "burglar", "break-in", "laptop"],
    "error": ["mistake", "inadvertent", "accident", "wrong", "misconfigur", "publicly accessible", "error"],
}


def keyword_type(report):
    """Pick the type with the most keywords in the report. No match means hacking."""
    text = report.lower()
    hits = {name: sum(word in text for word in words) for name, words in KEYWORDS.items()}
    return max(hits, key=hits.get)


def get_report(row):
    """Download one incident summary from VCDB, or reuse the saved copy."""
    CACHE.mkdir(exist_ok=True)
    saved = CACHE / f"{row['report_id']}.txt"
    if not saved.exists():
        with urlopen(VCDB + row["file"]) as page:
            summary = json.load(page)["summary"]
        saved.write_text(" ".join(summary.split()), encoding="utf-8")
    return saved.read_text(encoding="utf-8")


def read_csv(path):
    if not path.exists():
        return []
    with open(path, encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def run_test():
    done = {row["report_id"] for row in read_csv(RESULTS)}
    new_file = not RESULTS.exists()
    rows = read_csv(TEST_SET)
    with open(RESULTS, "a", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        if new_file:
            writer.writerow(["report_id", "human_type", "ai_type", "keyword_type", "evidence_ok"])
        for number, row in enumerate(rows, start=1):
            if row["report_id"] in done:
                continue
            report = get_report(row)
            suggestion = helper.ask_model(report)
            evidence_ok = helper.is_in_report(suggestion.evidence, report)
            writer.writerow([row["report_id"], row["human_type"], suggestion.type, keyword_type(report), int(evidence_ok)])
            file.flush()
            print(f"{number}/{len(rows)}  people: {row['human_type']}  AI: {suggestion.type}", flush=True)


def print_scores():
    results = read_csv(RESULTS)
    total = len(results)
    ai_right = sum(row["ai_type"] == row["human_type"] for row in results)
    keyword_right = sum(row["keyword_type"] == row["human_type"] for row in results)
    evidence_ok = sum(row["evidence_ok"] == "1" for row in results)

    print(f"\nAI chose the same type as people:      {ai_right}/{total} ({ai_right / total:.0%})")
    print(f"Keyword search chose the same type:    {keyword_right}/{total} ({keyword_right / total:.0%})")
    print(f"AI's evidence was really in the report: {evidence_ok}/{total} ({evidence_ok / total:.0%})")

    print("\nBy type:")
    for name in helper.TYPES:
        group = [row for row in results if row["human_type"] == name]
        ai = sum(row["ai_type"] == name for row in group)
        keyword = sum(row["keyword_type"] == name for row in group)
        print(f"  {name:<9} AI {ai}/{len(group)}   keywords {keyword}/{len(group)}")

    mistakes = Counter((row["human_type"], row["ai_type"]) for row in results if row["ai_type"] != row["human_type"])
    print("\nMost common AI mistakes:")
    for (human, ai), count in mistakes.most_common(5):
        print(f"  people said {human}, AI said {ai}: {count}")


if __name__ == "__main__":
    run_test()
    print_scores()
