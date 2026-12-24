# TEDx ICAR-NAARM Website (Streamlit demo)

A working demo of the full site structure from the proposal document: Home,
About, Events, Speakers, Our Team, Gallery, Explore TED and Contact, plus a
categorised footer and the TEDx independence disclaimer.

## Run locally

1. Install Python 3.10+ from python.org.
2. From this folder (`tedx_site`) run:

```
pip install -r requirements.txt
streamlit run app.py
```

The site opens at http://localhost:8501.

## Deploy free on Streamlit Community Cloud

1. Push this whole `tedx_site` folder to a GitHub repository (keep the folder
   layout exactly as is, including `.streamlit/config.toml`).
2. Go to https://share.streamlit.io and sign in with GitHub.
3. Create app -> pick the repo -> main branch -> main file path `app.py`.
4. Deploy. You get a public demo link like
   `https://<your-app-name>.streamlit.app`, free, HTTPS included.

Notes for the cloud deploy:
- No secrets are needed; the app is fully self-contained.
- Form submissions are written to `submissions.json` for demo purposes only;
  on Community Cloud they reset on each redeploy. Swap in Formspree or a
  Google Form link before using them to collect real entries.

## Posters and photos: where they live

Keep every image inside the repo, in `assets/`:

| Folder | Contents | Naming |
|---|---|---|
| `assets/posters/` | Edition posters (portrait) | `edition01.jpg` |
| `assets/speakers/` | Speaker photos (square) | `firstname-lastname.jpg` |
| `assets/team/` | Team photos (square) | `firstname-lastname.jpg` |
| `assets/gallery/` | Event photos (4:3 crop works best) | any name |

Rules: JPEG or WebP, under ~300-500 KB each, web-sized exports (about
1200 px on the long edge). Reference each file in the matching `image`
field of `data.json` (for example `assets/posters/edition01.jpg`). Every
push to GitHub redeploys the site with the new images automatically.

## Hosting details

- Platform: Streamlit Community Cloud, free tier.
- Public link: `https://<app-name>.streamlit.app` (HTTPS included).
- The repo `ramgopalpaleti/icc-naarm-tedx-demo` is the deploy source;
  branch `main`, main file `app.py`.
- Idle apps sleep after a stretch of no visits; opening the link wakes
  the app in a few seconds. A weekly visit keeps it warm.
- Community Cloud does not support custom domains. For a branded URL
  later, buy a domain (about ₹1,000/year) and move the site to Vercel or
  Netlify as a static export, or point the domain at the new host.
- Running cost of this setup: ₹0 per month.

## Customise (all content lives in one file)

Everything shown on the pages comes from `data.json`:
- `site`: name, tagline, email, socials, maps query.
- `edition`: theme, date, venue, schedule, registration URL, speaker list.
- `team`, `gallery`, `explore`, about texts, objectives, disclaimer.

To add a photo, put its URL (or a path inside `assets/`) in the `image`
field of a speaker, team member or gallery item. Empty `image` renders a
styled placeholder.

## Branding checklist before publishing

- Use the exact TED-approved licensed event name everywhere.
- Use the TEDx event logo from the TEDx branding kit, not the TED logo.
- Keep the TEDx independence disclaimer visible.
- Verify permitted use of ICAR-NAARM institutional identity.

## Design system

All styling tokens live in `assets/css/design_system.css` and load on every page from `components/boot.py`.
Python helpers live in `components/ui.py`.

| Area | Classes / helpers |
|---|---|
| Colour tokens | `--tedx-red`, `--tedx-red-dark`, `--tedx-black`, `--tedx-grey-900`, `--tedx-white`, `--tedx-grey-100`, `--tedx-body` |
| Type | `ds-display`, `ds-h1`..`ds-h4`, `ds-lead`, `ds-body`, `ds-small`, `ds-eyebrow` / `heading()`, `lead()`, `eyebrow()` |
| Spacing | `--sp-1`..`--sp-10` (4px base), `--section-y` |
| Buttons | `ds-btn--primary`, `--secondary`, `--ghost` / `button()`, `button_row()` |
| Cards | `ds-card`, `--flat`, `--inverse`, `--accent` / `card()`, `stat()`, `tag()` |
| Images | `ds-ratio--1x1/4x3/3x4/16x9/21x9`, `ds-img--mono`, placeholder / `image()` |
| Sections | `ds-section`, `--alt`, `--inverse`, `ds-motif` / `section()`, `grid()` |
| Breakpoints | 1280, 1024, 768, 425 |
| States | hover on buttons, cards, links; red `:focus-visible` outline; reduced motion |

Check it: `python tests/test_design_system.py`

## Adding an edition

Edition data lives in `content/editions.json`, apart from permanent content in `data.json`.

1. Copy the block in `content/EDITION_TEMPLATE.json` into the `editions` list.
2. Give it a new `id` / `number` (for example `"02"`).
3. Set `status`: `upcoming` for the next event, `past` once it has happened.
4. Fill only confirmed details. Empty fields show "To be announced".
5. Put the cover at the `cover` path, for example `assets/images/events/edition02.jpg`.

The newest non-past edition is shown first on Home and Events. Past editions appear
in the archive, each with its own page at `/Events?edition=<id>`.

## Form storage

The Contact page says "received" only after storage confirms the save.

| Where the app runs | Without secrets | To save for real |
|---|---|---|
| Your computer | Saves to `submissions.json` | Nothing needed |
| Streamlit Community Cloud | Forms say storage is off (the disk is wiped on restart) | Add a webhook in App -> Settings -> Secrets |

Free Google Sheet set-up: follow `docs/forms_webhook_apps_script.gs`, then paste the block from
`.streamlit/secrets.example.toml` into the app's Secrets. Each submission is posted as JSON:
`{"kind", "submitted_at", "id", "data": {...}}`. With `webhook_expect = "ok"`, any other reply
(for example "forbidden" on a wrong key) is reported to the visitor as a failed save.
