import sys, time, pathlib, requests, pandas as pd

BASE = "https://api.openf1.org/v1"
OUT = pathlib.Path("data")
ENDPOINTS = ["drivers", "laps", "stints", "pit", "weather",
             "race_control", "session_result", "starting_grid"]
YEARS = [int(y) for y in sys.argv[1:]] or [2026]

def fetch(endpoint, **params):
    for attempt in range(6):
        time.sleep(2.1)  # stay under 30 requests/min
        r = requests.get(f"{BASE}/{endpoint}", params=params, timeout=60)
        if r.status_code == 429:
            time.sleep(15 * (attempt + 1))
            continue
        if r.status_code == 404:  # no results
            return []
        r.raise_for_status()
        return r.json()
    raise RuntimeError(f"gave up: {endpoint} {params}")

OUT.mkdir(exist_ok=True)
now = pd.Timestamp.now(tz="UTC")
for year in YEARS:
    for name in ("meetings", "sessions"):
        rows = fetch(name, year=year)
        pd.DataFrame(rows).to_parquet(OUT / f"{name}_{year}.parquet")
    sessions = fetch("sessions", year=year)
    for s in sessions:
        if pd.Timestamp(s["date_end"]) > now:
            continue  # skip sessions that haven't finished
        sk = s["session_key"]
        for ep in ENDPOINTS:
            f = OUT / ep / f"{sk}.parquet"
            if f.exists():
                continue  # resumable
            f.parent.mkdir(parents=True, exist_ok=True)
            pd.DataFrame(fetch(ep, session_key=sk)).to_parquet(f)
            print(year, s["session_name"], ep, flush=True)