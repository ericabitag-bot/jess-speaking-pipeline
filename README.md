# Dr. Jess — Paid Speaking Pipeline

A dashboard of speaking opportunities that **pay Dr. Jessica B. Stern or cover her travel**, each with proof quoted from the organizer's page and a drafted pitch.

- **Dashboard:** `index.html` (served by GitHub Pages). Each lead has a button that opens the submission page, or a pre-filled email for direct pitches, plus Copy pitch, Mark applied and Skip.
- **Leads:** `data/leads.json`
- **Jess's facts for pitches:** `data/profile.json`. Fill in bio, reel link, phone and fee range here, and future pitches will use them.
- **Research:** `scripts/research.py` runs every Monday through GitHub Actions (`.github/workflows/research.yml`), uses Claude with web search, and commits new leads. Run it any time from **Actions → Weekly speaking research → Run workflow**.

Nothing is ever sent or submitted automatically.

Setup: add the repository secret `ANTHROPIC_API_KEY` (Settings → Secrets and variables → Actions).
