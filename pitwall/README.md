# Pit Wall Lab

Race telemetry, replay, pace, strategy and machine-learning analysis for Formula 1 sessions,
built on the free [OpenF1](https://openf1.org) API. Unofficial fan project for personal,
non-commercial analysis; not affiliated with Formula 1.

| Tab | What you get |
|---|---|
| **Overview** | classification, position-by-lap chart, gap-to-leader chart (official timing), tyre strategy |
| **Replay** | animated race: every car on the track map, live leaderboard with gaps, tyres, pit status, race-control messages, click a driver for speed/gear/throttle/brake. Exportable as one HTML file |
| **Telemetry** | any two laps: speed, throttle, brake, gear, delta time, who was faster where (minisector map), corner-by-corner braking points and speeds, g-g diagram |
| **Pace & tyres** | clean-lap filter (with reasons), fuel-corrected race pace ranking, lap-time charts, tyre degradation per stint with 95% intervals |
| **Strategy** | every pit stop with the real race time it cost; a what-if simulator for different tyre plans |
| **ML lab** | two lap-time models tested on unseen stints, feature importance, who beat the model, driving-style map |
| **Live** | the same analysis updating live: replay any past race as if live (free), or follow a real session (paid OpenF1 account) |
| **How it's calculated** | every formula, assumption, and how it was validated against official numbers |

## Install (Windows, macOS or Linux)

Needs Python 3.10 or newer.

```bash
# in the unzipped folder (Git Bash on Windows works fine)
python -m venv .venv
source .venv/Scripts/activate        # Windows Git Bash.  macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py
```
Your browser opens the app. Pick a season → event → session → **Load session**.
The first load of a session downloads ~50 files (1-2 minutes, throttled to stay inside the free
tier); after that it loads instantly from the cache in `~/.pitwall_cache` (safe to delete).

Shareable link to a session: `http://localhost:8501/?session_key=9590`

## Run the tests
```bash
python -m pip install pytest
python -m pytest -q
```
13 tests check each calculation on data where the right answer is known exactly (a car on a
circle, synthetic races with known tyre wear and fuel effect, deliberately wrong lap stamps…).

## Data access in 2026 (important)
- **OpenF1 historical data (2023 onwards) is free**, no account. It becomes available after
  each session. This app uses it.
- **Live data during a session** needs a paid OpenF1 account. Set it before starting the app:
  ```bash
  export OPENF1_USERNAME="you@example.com"
  export OPENF1_PASSWORD="..."
  ```
  Never put your password in the code or commit it to GitHub.
- Since October 2026 the official F1 live-timing archive (used by the FastF1 library) needs
  an F1 TV subscription. This app doesn't depend on it.
- Off-season, use **Live → Replay as live** to test everything with real races.

## Project layout
```
app.py                    Streamlit dashboard
METHODS.md                every calculation explained + validation results
pitwall/
  openf1.py               API client: rate limiter, retries, gzip cache, optional login
  session.py              loading a session; lap table (tyres, pits, SC/VSC, gaps, weather)
  track.py                racing-line model from positions; start-line calibration; corners
  telemetry.py            lap telemetry aligned to the timing line; delta time; corners; g
  pace.py                 clean laps, fuel correction, degradation, race pace
  strategy.py             pit stop losses
  ml.py                   physics-informed + boosted lap-time models, CV, strategy simulator
  style.py                driving-style map (corner metrics → PCA → k-means)
  replay.py + replay_template.html   the animated replay (self-contained HTML/JS)
  live.py                 live sources (replay-as-live, OpenF1 live) and live insights
  viz.py                  Plotly charts
tests/test_calculations.py
```

## Ideas to extend it (good portfolio steps)
- Qualifying analysis: sector-by-sector theoretical best laps, track evolution across Q1-Q3.
- A tyre model trained across *many* races of a season (more data → better ML than one race).
- Overtake prediction from closing rate, tyre-age difference and DRS/overtake-mode use.
- Sprint vs Grand Prix pace comparison on the same weekend.
- Push it to GitHub with the tests running in GitHub Actions (like the drone firmware repo).

## Deploying and running live

**On your laptop during a race (simplest):** `export OPENF1_USERNAME=... OPENF1_PASSWORD=...` (Windows: `set`), then `streamlit run app.py`, then press **🔴 Go live (current session)** in the sidebar.

**Online (Streamlit Community Cloud, free):**
1. Push this folder to a GitHub repo (`.gitignore` already keeps secrets out).
2. share.streamlit.io → Create app → pick the repo, branch `main`, file `app.py`.
3. Advanced settings → Python 3.12, and paste the contents of `.streamlit/secrets.toml.example` with your values into **Secrets**.
4. Deploy. Pushing to GitHub redeploys automatically.

Notes: one race uses ~350 MB of memory, so keep `PITWALL_MAX_SESSIONS` at 2–3 on the free tier. Apps sleep after 12 h without visitors (first visit wakes it in ~30 s). The disk cache is wiped on restart, which is fine.

**Live mode** polls OpenF1 once every 2 s for *all* viewers together (shared poller), and builds the track map from an earlier session at the same circuit (practice or qualifying of the same weekend), so the map works from lap 1. During a session OpenF1 needs a paid account; afterwards the same button works for free. If you use your paid account, keep the app private or set `APP_PASSWORD`; don't run a public live-timing site on it.
