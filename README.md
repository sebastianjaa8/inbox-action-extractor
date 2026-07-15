# inbox-action-extractor

Paste in a messy email thread. Get back a clean action-item list: what needs
to happen, who owns it (if stated), and by when (if stated). Output as
Markdown and CSV.

Most threads bury the actual asks in reply-chains, greetings, and context.
This pulls just the asks out, in a format you can drop into a task tracker or
a status update.

## Quickstart

```bash
git clone https://github.com/<your-username>/inbox-action-extractor.git
cd inbox-action-extractor
python -m venv .venv
source .venv/Scripts/activate   # Windows Git Bash; use .venv/bin/activate on macOS/Linux
pip install -e .
pip install anthropic           # or: pip install openai
export ANTHROPIC_API_KEY=sk-...  # or OPENAI_API_KEY, see Providers below
python -m inbox_action_extractor.cli examples/sample-thread.txt --stdout
```

This writes `action-items.md` and `action-items.csv` to the current directory
and also prints the Markdown table to your terminal.

## Example

Input (`examples/sample-thread.txt`):

```
From: Alice
To: Bob, Team
Subject: Launch prep

Hey team,

Bob, can you send the updated pricing sheet to finance by Wednesday?
Also, someone needs to review the landing page copy before we go live Friday.
I'll handle the press release myself, no deadline on that one yet.

Thanks,
Alice
```

Output (`action-items.md`):

```
| # | Action | Owner | Deadline |
|---|--------|-------|----------|
| 1 | Send the updated pricing sheet to finance | Bob | Wednesday |
| 2 | Review the landing page copy | n/a | Friday |
| 3 | Handle the press release | Alice | n/a |
```

Output (`action-items.csv`):

```
description,owner,deadline
Send the updated pricing sheet to finance,Bob,Wednesday
Review the landing page copy,,Friday
Handle the press release,Alice,
```

## Usage

```
python -m inbox_action_extractor.cli INPUT [--out-md FILE] [--out-csv FILE] [--provider anthropic|openai] [--stdout]
```

- `INPUT` — path to a `.txt` file, a raw `.eml` file, or `-` to read from stdin.
- `--out-md` — Markdown output path (default `action-items.md`).
- `--out-csv` — CSV output path (default `action-items.csv`).
- `--provider` — force `anthropic` or `openai`. If omitted, it's read from
  `LLM_PROVIDER`, or auto-picked based on which API key is set.
- `--stdout` — also print the Markdown table to the terminal.

You can also pipe text directly instead of pointing at a file:

```bash
pbpaste | python -m inbox_action_extractor.cli - --stdout
```

## Providers

The extraction call is provider-swappable. Set one of these environment
variables and the matching API key:

| Provider | Env var to set | API key env var |
|----------|-----------------|------------------|
| Anthropic | `LLM_PROVIDER=anthropic` (or leave unset with only `ANTHROPIC_API_KEY` set) | `ANTHROPIC_API_KEY` |
| OpenAI | `LLM_PROVIDER=openai` (or leave unset with only `OPENAI_API_KEY` set) | `OPENAI_API_KEY` |

Only the SDK for your chosen provider needs to be installed
(`pip install anthropic` or `pip install openai`).

## How it's built

- Input parsing (`.txt` / `.eml` / stdin), prompt building, response parsing,
  and Markdown/CSV formatting are all plain, deterministic Python with no
  network calls, covered by unit tests in `tests/`.
- The one network call (`inbox_action_extractor.llm.call_llm`) is a thin,
  swappable boundary. Tests mock it; nothing in the test suite hits a live
  API or costs money to run.

## Running tests

```bash
pip install -r requirements-dev.txt
pytest
```

## License

MIT, see `LICENSE`.
