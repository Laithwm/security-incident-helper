# Security incident helper

Reads a security incident report and suggests:

- the **type** of incident (hacking, malware, social, misuse, physical or error)
- the **sentence that shows it**, copied from the report
- the **details that are missing**, such as when it happened or how the attacker got in

A person approves or corrects the type, and both answers are saved in a small SQL database.

The AI model runs on your own computer with [Ollama](https://ollama.com), so reports are not sent to an online AI service.

## Run it (Windows)

1. Install Ollama, then download the model: `ollama pull qwen3.5:4b`
2. In this folder, set up Python once:

   ```
   python -m venv .venv
   .venv\Scripts\python -m pip install -r requirements.txt
   ```

3. Start it: `.venv\Scripts\python helper.py`

Run the checks with `.venv\Scripts\python -m pytest`. They don't need the model.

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
- **Older reports.** The test uses incidents from 2018 to 2026, and the model may have seen some of the older ones in training.

This is why a person makes the final decision.

## Data

`data/reports.csv` holds 20 sample incident summaries, and `data/human_labels.csv` holds the types people gave them. `data/test_set.csv` lists the 102 test incidents, which `score.py` downloads. All of it comes from the [VERIS Community Database](https://github.com/vz-risk/vcdb), used under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Changes: 20 incidents from 2026 were selected as samples and 102 from 2018 to 2026 for the test, and only the fields needed here were kept. No data from any employer is used.
