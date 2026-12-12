# What's next NYC

Track 1, City Hall Decoded. A guide for New Yorkers who just lost a job: which
help they can get, in what order, who to call, and which rules changed.
Claude (`claude-opus-5-5`) decides what to look up; every fact comes from Tavily.

## Run

1. Put `ANTHROPIC_API_KEY` and `TAVILY_API_KEY` in `.env` at the repo root.
2. `.venv/Scripts/python whats-next/app.py` (or `uv run whats-next/app.py`)
3. Open http://127.0.0.1:8000

Check every Tavily feature without Claude: `.venv/Scripts/python whats-next/smoke.py`
(add `--research` to include Research, about a minute).

## The five Tavily skills

| Skill | In the app | Try |
|---|---|---|
| Search | `tavily_search`, `tavily_extract`, `tavily_map`, `tavily_crawl` on official sites | "Can I get SNAP while on unemployment?" |
| Entity | `show_agency`: a who-to-call card read from the agency's own page | "Who do I call to file for unemployment?" |
| List | `show_list`: places as rows, duplicates merged, a source per row | "List food pantries near Jackson Heights" |
| Monitor | `watch_page` saves a baseline in `monitors.json`; `check_watched_pages` reports changed lines | "Watch that rule for me", then "Has anything changed?" |
| Research | `tavily_research`: a cited report, about a minute | "Build my full plan: laid off, two kids, no income" |

## For the UI

`index.html` is a plain test page; replace it freely. The backend is two calls.

`POST /chat` with `{"session": "<any id>", "message": "<text>"}` answers with one
JSON object per line until the turn is done:

| `type` | Fields | Meaning |
|---|---|---|
| `text` | `text` | Next piece of Claude's answer (markdown) |
| `tool` | `name`, `input` | A Tavily call or a card is starting |
| `progress` | `text` | Research is still running |
| `agency` | `card` {name, what_it_does, phone, hours, address, website, tip, source_url} | Who-to-call card; only `name`, `what_it_does`, `source_url` are always there |
| `list` | `title`, `note`, `rows` [{name, address, hours, phone, note, source_url}] | A list of places |
| `watches` | `watches` [{url, label, what, since, checked, status}] | The watched pages, after a change |
| `break` | | Start a new answer bubble |
| `error` | `message` | Something to show the person |
| `done` | | The turn finished |

`GET /watches` returns `{"watches": [...]}` for a "watching" panel.

Conversations live in memory and are gone on restart. Watched pages are kept in
`monitors.json`.

## The help map

http://127.0.0.1:8000/map — type a neighborhood or ZIP code. Four Claude + Tavily
searches run at once (food, benefits offices, job help, health coverage help) and
pin what they find, each place with its source. Addresses are placed with NYC
Planning's public GeoSearch. `/map?borough=Queens` (or `?area=...`) starts a
search on load, so the intake flow's last screen can link straight to it.

`POST /places` with `{"area": "...", "fresh": false}` streams one JSON object per
line: `tool` (a Tavily call, with `category`), `places` (`category`, `rows` with
`lat`/`lng` where the address was found, `found_at`, `saved`), `category_done`,
`error`, `done`. The last result per area is kept in `places-cache.json` and
reused unless `fresh` is true.

## The letter decoder

http://127.0.0.1:8000/letter — add a photo or PDF of a government letter (or use
the sample). Claude reads it, checks the rule behind it on the agency's own site
with Tavily, and shows what it means, the deadline with days left, the steps, and
who to call. It also compares the phone number and address printed on the letter
with the official page. Answers in English, Spanish, Chinese or Bengali.

`sample-letter.png` is a made-up notice, marked as a sample; every name in it is
invented. `make_sample_letter.py` redraws it (needs Pillow).

`POST /letter` with `{"session", "language", "media_type", "data"}` (base64 JPEG,
PNG, WebP or PDF) starts a letter; `{"session", "message"}` asks a follow-up.
Events are the chat's, plus `letter` with `card` {sender, letter_type, in_short,
what_it_means, deadline_date, deadline_label, days_left, deadline_what, steps,
contact_check, unclear}. The letter is held in memory for follow-ups and is gone
on restart.
