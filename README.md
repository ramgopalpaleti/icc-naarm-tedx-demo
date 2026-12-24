# TEDx ICAR-NAARM website

Python + Streamlit site for TEDx ICAR-NAARM, hosted on Streamlit Community Cloud.
Pages: Home, About, Events, Speakers, Our Team, Gallery, Explore TED, Contact.

| Item | Value |
|---|---|
| Entry point | `app.py` (do not rename — Streamlit Cloud runs this file) |
| Pages | `pages/1_About.py` … `pages/7_Contact.py` (thin wrappers around `app_pages/*`) |
| Python | 3.11 or 3.12 |
| Dependencies | `streamlit>=1.69,<2.0` only (`requirements.txt`) |
| Permanent content | `data.json` |
| Edition content | `content/editions.json` |
| Styles | `assets/css/design_system.css` + one file per page |

```
app.py                 entry point (Home)
pages/                 Streamlit pages (URL routes /About, /Events, ...)
app_pages/             page code
components/            header, footer, design-system helpers, illustrations
utils/                 data loading/validation, images, form validation, form storage
content/               editions.json + EDITION_TEMPLATE.json
assets/css/            stylesheets
assets/images/         logo, hero, about, events, speakers, team, gallery photos
docs/                  Google Apps Script receiver for contact forms
tools/                 optimize_images.py, check_css_hooks.py
tests/                 test suites (run all before deploying)
```

---

## 1. Run locally

```
cd tedx_site
python -m venv .venv
.venv\Scripts\activate            # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open http://localhost:8501. Locally, contact forms save to `submissions.json`.

Run the tests before every push:

```
python verify_pages.py
python tests/test_site.py
python tests/test_home.py
python tests/test_navigation.py
python tests/test_design_system.py
python tests/test_about_events.py
python tests/test_people.py
python tests/test_gallery.py
python tests/test_contact.py
python tests/test_explore.py          # add --offline to skip the live link check
```

## 2. Deploy on Streamlit Community Cloud

1. Push to the `main` branch of `ramgopalpaleti/icc-naarm-tedx-demo`.
2. First time only: on https://share.streamlit.io choose **Create app** → repository
   `ramgopalpaleti/icc-naarm-tedx-demo`, branch `main`, main file `app.py`.
   Under **Advanced settings** pick Python 3.12.
3. Every later push redeploys automatically (about a minute).
4. Secrets (for contact forms) go in **App → Settings → Secrets** — see section 8.

Notes: the Cloud disk is wiped on restart, so never rely on files written at runtime there.
`.streamlit/config.toml` hides Streamlit's default page list; the site header is the menu.

## 3. Update events

All edition data lives in `content/editions.json`. Only fill in confirmed details —
empty fields show "To be announced".

1. Copy the block from `content/EDITION_TEMPLATE.json` into the `editions` list.
2. Set a new `id` and `number` (e.g. `"02"`).
3. `status`: `upcoming` for the next event, `past` after it happens.
4. Fill `theme`, `year`, `date`, `venue`, `description`, `registration_url` when confirmed.
   The **Register Now** button appears only when `registration_url` is set.
5. Cover image: `assets/images/events/edition02.jpg`, set as `cover`.
6. Schedule: `"schedule": [{"time": "10:00", "item": "Opening"}]`.

The newest non-past edition is shown on Home and Events. Past editions go to the archive,
each with its own page at `/Events?edition=<id>`.

## 4. Add speakers

Speakers belong to an edition, in `content/editions.json`:

```json
"speakers": [
  {"name": "Full Name", "designation": "Scientist", "organisation": "ICAR-…",
   "bio": "Two or three lines.", "topic": "Talk title",
   "image": "assets/images/speakers/full-name.jpg", "talk_url": "https://www.youtube.com/watch?v=…"}
]
```

Portraits: 4:5 (e.g. 1200×1500). Each speaker gets a profile at `/Speakers?speaker=<id>-<name>`.
**Watch the talk** appears only when `talk_url` is set.

## 5. Update team members

In `data.json` → `team`, add people to their category (the 7 categories are fixed in order):

```json
{"name": "Full Name", "position": "Convenor", "intro": "One or two lines.",
 "image": "assets/images/team/full-name.jpg"}
```

Photos: 4:5. A category with no members shows "Team to be announced".

## 6. Add gallery photographs

Two places, both shown in the gallery:

| Where | Example |
|---|---|
| `data.json` → `gallery` | `{"image": "assets/images/gallery/stage-01.jpg", "caption": "Opening talk", "category": "On the TEDx Stage", "edition": "01", "size": "wide"}` |
| `content/editions.json` → an edition's `photos` / `videos` | `{"image": "...", "caption": "...", "category": "Meet the Speakers"}` / `{"title": "Highlights", "url": "https://www.youtube.com/watch?v=…"}` |

Categories: On the TEDx Stage, Meet the Speakers, Behind the Scenes, Audience and Community,
Performances and Activities, Event Highlights. `size`: `tall`, `wide` or `square` (optional).

Home page photo slots are listed in `assets/images/README.txt`.
Only use genuine, approved event photos. Missing files show a marked placeholder.

**Sample photos.** Until real photos exist, 11 slots hold free-licence stand-ins from
Wikimedia Commons (credits in `assets/images/SAMPLE_CREDITS.json`). Each shows a small
"Sample photo" tag that links to its source and licence. To replace one, save your real
photo under the **same file name** — the tag disappears automatically (the file no
longer matches the recorded sample). Tools:

```
python tools/fetch_sample_photos.py --list           # which slots are sample / real / empty
python tools/fetch_sample_photos.py --slot 12        # fetch a sample for one empty slot
python tools/fetch_sample_photos.py --drop 7         # remove a sample that does not fit
```

**Optimise photos before committing** (keeps pages fast; files over 1.5 MB are skipped by the site):

```
python tools/optimize_images.py --dry-run
python tools/optimize_images.py
```

## 7. Edit permanent content

`data.json`: site name, welcome text, email, address, social links (`site.socials[].url`,
left empty until official), About copy (`about.ted`, `about.tedx`, `about.local` incl. vision
and mission), objectives, Explore TED descriptions, disclaimer.

## 8. Configure contact form storage

The Contact page says "received" only after storage confirms the save.

| Where the app runs | Without secrets | To save for real |
|---|---|---|
| Your computer | Saves to `submissions.json` | Nothing needed |
| Streamlit Community Cloud | Forms say storage is off | Add the webhook below |

Free Google Sheet webhook:

1. Create a Google Sheet → Extensions → Apps Script → paste `docs/forms_webhook_apps_script.gs`.
2. Project Settings → Script properties → add `SHARED_KEY` = a long random string.
3. Deploy → New deployment → Web app → Execute as **Me**, access **Anyone** → copy the `/exec` URL.
4. In Streamlit Cloud → App → Settings → Secrets paste (see `.streamlit/secrets.example.toml`):

```toml
[forms]
backend = "webhook"
webhook_url = "https://script.google.com/macros/s/YOUR_DEPLOYMENT_ID/exec?key=YOUR_SHARED_KEY"
webhook_expect = "ok"
```

Each form type gets its own tab (speaker, join, collaborate, enquiry). A wrong key makes the
script reply "forbidden", which the site reports to the visitor as a failed save.
Never commit `.streamlit/secrets.toml` (it is git-ignored).

## 9. After upgrading Streamlit

```
python tools/check_css_hooks.py
```

It confirms every Streamlit element the CSS styles still exists in the new version.

## Branding checklist before publishing

- Use the exact TED-approved licensed event name everywhere.
- Use the TEDx event logo from the TEDx brand kit for TEDx branding; the ICAR-NAARM logo only with permission.
- Keep the disclaimer: "This independent TEDx event is operated under license from TED."
- Confirm vision/mission wording (`data.json` → `about.local`) with the organisers.
