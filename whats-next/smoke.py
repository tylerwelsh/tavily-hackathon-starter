"""Checks every Tavily feature the app uses, with the real key, without Claude.

    .venv/Scripts/python whats-next/smoke.py            # all but Research
    .venv/Scripts/python whats-next/smoke.py --research # also Research (about a minute)
"""
import sys
import time

import app

if app.web is None:
    sys.exit("TAVILY_API_KEY is missing in .env")

events = []
DOL = "https://dol.ny.gov/services/ui/call"
CHECKS = [
    ("Search", "tavily_search", {"query": "unemployment insurance Telephone Claims Center hours", "include_domains": ["dol.ny.gov"]}),
    ("Extract", "tavily_extract", {"urls": [DOL], "query": "phone number and hours"}),
    ("Map", "tavily_map", {"url": "https://www.nyc.gov/site/hra/index.page", "instructions": "Pages about applying for SNAP food benefits"}),
    ("Crawl", "tavily_crawl", {"url": "https://www.nyc.gov/site/hra/help/snap-benefits-food-program.page", "instructions": "How to apply for SNAP and where to go in person"}),
    ("Entity card", "show_agency", {"name": "NYS DOL Telephone Claims Center", "what_it_does": "Takes unemployment claims by phone.", "source_url": DOL}),
    ("List", "show_list", {"title": "Test list", "rows": [{"name": "A", "source_url": DOL}, {"name": "a ", "source_url": DOL}]}),
    ("Monitor: watch", "watch_page", {"url": DOL, "label": "Smoke test: claims line hours", "what": "hours representatives are available"}),
    ("Monitor: check", "check_watched_pages", {}),
]
if "--research" in sys.argv:
    CHECKS.append(("Research", "tavily_research", {"input": "What is the phone number of the New York State unemployment Telephone Claims Center? Cite dol.ny.gov."}))

failed = 0
for label, name, args in CHECKS:
    started = time.time()
    try:
        result, is_error = app.run_tool(name, args, events.append)
    except Exception as exc:
        result, is_error = {"error": app.explain(exc)}, True
    failed += is_error
    summary = str(result)[:150].replace("\n", " ")
    print(f"{'FAIL' if is_error else 'ok  '}  {label:<15} {time.time() - started:5.1f}s  {summary}")

# leave no test entry behind in the saved watches
with app.watch_lock:
    app.save_watches([w for w in app.load_watches() if not w["label"].startswith("Smoke test")])
print(f"\n{len(CHECKS) - failed} of {len(CHECKS)} passed; {len(events)} events sent to the page")
sys.exit(1 if failed else 0)
