# Security incident helper

Reads a security incident report and suggests:

- the **type** of incident (hacking, malware, social, misuse, physical or error)
- the **sentence that shows it**, copied from the report
- the **details that are missing**, such as when it happened or how the attacker got in

A person approves or corrects the type, and both answers are saved in a SQL database. The helper then shows a **checklist of next steps** for that type and drafts a **short summary for a manager** to edit.

![The screen: a report with the AI's evidence marked, the suggested type, the next steps and a draft summary](docs/screen.png)

*The report in this picture is made up.*

The AI model runs on your own computer with [Ollama](https://ollama.com), so reports are not sent to an online AI service.

## Run it (Windows)

1. Install Ollama, then download the model: `ollama pull qwen3.5:4b`
2. In this folder, set up Python once:

   ```
   python -m venv .venv
   .venv\Scripts\python -m pip install -r requirements.txt
   ```

3. Start it: double-click `start.bat`. The screen opens in your browser.

To try it without a report of your own, click **Use a sample**.

Run the checks with `.venv\Scripts\python -m pytest`. They don't need the model.

## What the AI does and doesn't do

| Part | Who does it |
|---|---|
| Suggest the type, quote the evidence, find the details | The AI |
| Check that the quotes really are in the report | Ordinary code |
| Decide the type | A person |
| Choose the next steps | A fixed list in `next_steps.py`, so the advice is always the same |
| Draft the summary | The AI, then a person edits it |

The next steps draw on public guidance from the UK's NCSC, CISA in the US and Ireland's Data Protection Commission. They are general steps, so a real team would swap in its own procedures.

## How well it works

I tested it on 102 reports it had never seen, 17 of each type, and compared it with a simple keyword search. The right answer is the type people gave each incident in the public database.

| | Keyword search | This helper |
|---|---|---|
| **All reports** | 64 of 102 (63%) | **85 of 102 (83%)** |
| hacking | 14 of 17 | 15 of 17 |
| malware | 13 of 17 | 13 of 17 |
| social | 8 of 17 | 12 of 17 |
| misuse | 8 of 17 | 17 of 17 |
| physical | 14 of 17 | 16 of 17 |
| error | 7 of 17 | 12 of 17 |

The evidence it quoted was word for word in the report 98 times out of 102. When it isn't, the helper shows a warning.

With 102 reports, the true score could reasonably be anywhere from about 75% to 89%.

To repeat the test, delete `data/test_results.csv` and run `.venv\Scripts\python score.py`. It took about 15 minutes on a laptop with a 4 GB graphics card.

## Where it goes wrong

- **Lost or dumped papers and devices.** It called four of these physical theft. The database counts them as errors.
- **Email accounts taken over through phishing.** It sometimes says hacking and misses that a person was tricked first.
- **Right words, wrong answer.** The quote check proves the words are in the report. It does not prove they answer the question.
- **One type per report.** Real incidents can be several types at once, and the test only used reports with one.
- **The missing details have not been scored**, only the type and the evidence.
- **The summary is a draft and has not been scored.** The helper warns about numbers that aren't in the report, but it can't spot other mistakes. In a try-out on 10 reports it got a few details wrong, such as how two events were connected.
- **Older reports.** The test uses incidents from 2018 to 2026, and the model may have seen some of the older ones in training.

This is why a person makes the final decision and checks the summary.

## Data

`data/reports.csv` holds 20 sample incident summaries, and `data/human_labels.csv` holds the types people gave them. `data/test_set.csv` lists the 102 test incidents, which `score.py` downloads. All of it comes from the [VERIS Community Database](https://github.com/vz-risk/vcdb), used under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Changes: 20 incidents from 2026 were selected as samples and 102 from 2018 to 2026 for the test, and only the fields needed here were kept. No data from any employer is used.
