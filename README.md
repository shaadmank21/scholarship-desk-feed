# Scholarship Desk – daily notifier (free, no website needed)

**Feed link for the desk:** https://raw.githubusercontent.com/shaadmank21/scholarship-desk-feed/main/data/feed.json

**Still to do (owner only):** add the three secrets `GMAIL_USER`, `GMAIL_APP_PASSWORD`, `EMAIL_TO` under Settings → Secrets and variables → Actions. Until then the daily run works but saves the email to `state/last_email.html` instead of sending it.

Runs every 3 hours (email at most once a day, after 08:00 Dhaka) on GitHub's free servers and:

1. **Emails you deadline reminders** 30, 14, 7, 3, 1 and 0 days before each tracked deadline.
2. **Finds new leads**: reads scholarship RSS feeds and Google News, keeps only *fully funded master's and PhD* items in
   food / chemistry / agriculture / biotech, and lists them as "unverified leads".
3. **Watches official pages** of your tracked programmes and tells you when one changes,
   so you can re-check the deadline.
4. **Finds matching openings by itself** (`finder.py`, no AI service): reads the sites under `sources` in `config.json` and your LinkedIn alert emails,
   scores each one against the profile, and adds the good ones to the desk as "Found automatically".
4. **Checks every link once a week.** A link that is gone (page not found, dead website, or a redirect to a
   different site) on two checks in a row is emailed to you and marked "Link issue" in the desk.
   Sites that simply block robots are not reported as broken.
5. **Updates `data/feed.json`.** Your desk reads this file when you are online. It shows new leads,
   updated deadlines, changed records and broken links.

## Setup (about 10 minutes)

1. Create a free account at github.com → **New repository** → name it `scholarship-desk-feed`,
   choose **Public** (the desk must be able to read the feed; it holds only scholarship data, no personal data).
2. **Add file → Upload files** → drag in everything from this folder, including the hidden
   `.github` folder. (If your computer hides it, create the file `.github/workflows/scholarship-notifier.yml`
   on GitHub with **Add file → Create new file** and paste the contents.)
3. Gmail app password: Google Account → Security → turn on 2-Step Verification → **App passwords** →
   create one called "Scholarship notifier" → copy the 16-letter password.
4. In the repo: **Settings → Secrets and variables → Actions → New repository secret**, add three secrets:
   - `GMAIL_USER`: the Gmail address that sends the email
   - `GMAIL_APP_PASSWORD`: the 16-letter app password
   - `EMAIL_TO`: `shaadman66@gmail.com`
5. **Actions** tab → enable workflows → **Scholarship notifier** → **Run workflow** (first test run).
   You should get an email within a minute (a digest is sent on Mondays or whenever there is news).
6. Open `data/feed.json` → click **Raw** → copy the URL →
   in your desk: **Settings → Automatic updates → Feed link** → paste → **Save and check now**.

## Customise

Edit `config.json` directly on GitHub (pencil icon):

- `track_ids` – which opportunities get reminders and page-watching (ids are listed in `data/opportunities.json`).
  Leave it empty `[]` to cover every fully funded entry with fit ≥ `min_fit`.
- `remind_days` – e.g. `[45, 30, 14, 7, 3, 1, 0]`.
- `link_check_days` – how often links are checked (default 7).
- `regional_domains` – sites (e.g. Saudi `.sa`) that GitHub's US servers often can't reach; never reported as broken.
- `link_ignore_ids` – entries checked by hand that block automated checks (POSTECH and SUSTAGRI, verified 14 Dec 2026).
- `keywords.exclude_topics` – headline words that drop a lead (journalism, cyber, business …).
- `rss_feeds` and `keywords` – add sources or words; a lead must contain a field word, a funding word and a level word.

To correct or add an opportunity, edit `data/opportunities.json` (same format as the desk). The desk picks up
changed deadlines, links or funding on the next sync and marks them **Updated**.

## Notes

- Local test: `python notifier.py --dry-run --force-email --check-links` writes the email to `state/last_email.html`.
- Reminders go to the ids in `track_ids` (the desk's starting shortlist). The desk keeps your own saved list in your browser,
  so if you save new ones there, add their ids here too (each one's id is shown in `data/opportunities.json`).
- GitHub can pause scheduled workflows in repositories with no activity for 60 days; the bot's daily commit
  normally keeps it active. If emails stop, open **Actions** and re-enable the workflow.
- Leads are **unverified**. Check every one on its official page before adding it.
