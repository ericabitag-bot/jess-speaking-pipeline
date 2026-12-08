# Dr. Jess — Paid Speaking Pipeline

A dashboard of speaking opportunities that **pay Dr. Jessica B. Stern or cover her travel**, each with proof quoted from the organizer's page and a drafted pitch.

- **Dashboard:** `index.html` (served by GitHub Pages). Each lead has a button that opens the submission page, or a pre-filled email for direct pitches, plus Copy pitch, Mark applied and Skip.
- **Leads:** `data/leads.json`
- **Jess's facts for pitches:** `data/profile.json`. Fill in bio, reel link, phone and fee range here, and future pitches will use them.
- **Research (free):** every Monday a Claude scheduled task on Erica's Mac searches for new paid opportunities, adds them to `data/leads.json`, runs `scripts/images.py` and pushes here. It uses the existing Claude plan, so there is no extra cost. The Mac must be on and awake.
- **Optional paid backup:** `scripts/research.py` + `.github/workflows/research.yml` can run in GitHub's cloud (manual only) if an `ANTHROPIC_API_KEY` secret is ever added. It is not needed.

Nothing is ever sent or submitted automatically.

Cost: $0. GitHub Pages is free for public repos, and the weekly research uses the existing Claude plan.
