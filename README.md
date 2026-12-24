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
