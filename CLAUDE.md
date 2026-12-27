# Scholarship desk – rules for the daily update

This repository powers Md Shadman Khan's personal scholarship desk (live site: https://shaadmank21.github.io/scholarship-desk-feed/, served from the top folder; `docs/` holds a copy).

- The list lives in `data/opportunities.json`. Copy the structure of an existing entry exactly (same keys).
- After editing it, run `python tools/build_site.py` and commit everything it changed (`data/`, `index.html`, `feed.json`, `docs/`) together.
- Every entry needs `degree` ("MS", "PhD" or "Both") and `prof` (true when a professor, lab or project pays; the page's Professor-funded filter uses it). PhD ids start with `phd-` and short names with `PhD · `.
- Only add **fully funded** master's and PhD positions (tuition + living, or a salaried PhD job) in food, chemistry, agriculture or close fields, with a deadline on or after today, open to Bangladeshi citizens, in Europe, USA, Canada, Saudi Arabia, South Korea or Japan (Türkiye allowed with a warning). Application fee must be none or ≤ USD 100 (`fee.usd`); IELTS ≤ 7.0 or MOI.
- Verify every fact on the official page (`verify.level` = "Official") or two reputable sources ("Secondary"). Never invent amounts, dates or links. Put programmes you checked and rejected in `data/excluded.json` with the reason.
- Never touch repository secrets, and do not edit `.github/workflows` except to fix a broken run.
- `data/auto.json`, `data/details.json` and `data/professors.json` are written by `finder.py` every few hours. Do not edit them. When you have verified one of the openings, add it to `data/opportunities.json`; the duplicate disappears by itself.
