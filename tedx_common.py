"""Shared helpers for the TEDx ICAR-NAARM demo site."""
import json
import os

import streamlit as st

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE, "data.json")
SUBMISSIONS_PATH = os.path.join(BASE, "submissions.json")

RED = "#E62B1F"

_CSS_TEMPLATE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
section[data-testid="stSidebar"] { background: #111; }
section[data-testid="stSidebar"] * { color: #eee; }
.hero {
  background: linear-gradient(135deg, #111 0%, #2b2b2b 60%, __RED__ 130%);
  border-radius: 18px; padding: 64px 48px; margin-bottom: 28px; color: #fff;
}
.hero h1 { color: #fff; font-size: 52px; font-weight: 800; margin: 0 0 8px 0; }
.hero p { color: #ddd; font-size: 20px; max-width: 760px; }
.hero .chip {
  display: inline-block; background: __RED__; color: #fff; padding: 4px 14px;
  border-radius: 999px; font-size: 13px; font-weight: 600; letter-spacing: 2px;
  text-transform: uppercase; margin-bottom: 16px;
}
.section-title { font-size: 30px; font-weight: 800; margin: 36px 0 6px 0; }
.section-sub { color: #666; margin-bottom: 18px; }
.card {
  border: 1px solid #e6e6e6; border-radius: 14px; padding: 20px;
  background: #fff; height: 100%;
}
.card h3 { margin: 0 0 6px 0; font-size: 18px; }
.card p { color: #555; font-size: 14px; margin: 0; }
.avatar {
  width: 100%; border-radius: 12px; aspect-ratio: 1; object-fit: cover;
  margin-bottom: 12px; background: #f2f2f2;
}
.avatar-fallback {
  width: 100%; border-radius: 12px; aspect-ratio: 1; margin-bottom: 12px;
  background: linear-gradient(135deg, #1a1a1a, __RED__); color: #fff;
  display: flex; align-items: center; justify-content: center;
  font-size: 34px; font-weight: 800;
}
.photo-tile {
  border-radius: 12px; aspect-ratio: 4/3; background: repeating-linear-gradient(
    45deg, #f2f2f2, #f2f2f2 12px, #e9e9e9 12px, #e9e9e9 24px);
  display: flex; align-items: center; justify-content: center;
  color: #888; font-size: 13px; text-align: center; padding: 10px;
}
.footer {
  margin-top: 56px; padding: 32px 24px; background: #111; border-radius: 14px; color: #ccc;
}
.footer h4 { color: #fff; font-size: 13px; letter-spacing: 2px; text-transform: uppercase; }
.footer a { color: #ff6b52; text-decoration: none; }
.footer .disclaimer {
  border-top: 1px solid #333; margin-top: 20px; padding-top: 14px; font-size: 12px; color: #999;
}
div[data-testid="stForm"] { border: 1px solid #e6e6e6; border-radius: 14px; padding: 20px; }
</style>
"""

CSS = _CSS_TEMPLATE.replace("__RED__", RED)


@st.cache_data
def load_data():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def boot(title):
    st.set_page_config(
        page_title=f"{title} | TEDx ICAR-NAARM",
        page_icon="\U0001F534",
        layout="wide",
    )
    st.markdown(CSS, unsafe_allow_html=True)


def hero(chip, headline, text):
    st.markdown(
        f'<div class="hero"><span class="chip">{chip}</span>'
        f"<h1>{headline}</h1><p>{text}</p></div>",
        unsafe_allow_html=True,
    )


def section_title(title, sub=""):
    st.markdown(f'<p class="section-title">{title}</p>', unsafe_allow_html=True)
    if sub:
        st.markdown(f'<p class="section-sub">{sub}</p>', unsafe_allow_html=True)


def person_card(name, role, intro, image=""):
    initials = "".join(w[0] for w in name.split()[:2]).upper() or "?"
    if image:
        media = f'<img class="avatar" src="{image}" alt="{name}">'
    else:
        media = f'<div class="avatar-fallback">{initials}</div>'
    st.markdown(
        f'<div class="card">{media}<h3>{name}</h3><p><b>{role}</b></p>'
        f"<p>{intro}</p></div>",
        unsafe_allow_html=True,
    )


def link_card(title, desc, url):
    st.markdown(
        f'<div class="card"><h3>{title}</h3><p>{desc}</p></div>',
        unsafe_allow_html=True,
    )
    st.markdown(f"🔗 [Explore]({url})")


def save_submission(kind, payload):
    try:
        items = []
        if os.path.exists(SUBMISSIONS_PATH):
            with open(SUBMISSIONS_PATH, "r", encoding="utf-8") as f:
                items = json.load(f)
        payload = {"kind": kind, **payload}
        items.append(payload)
        with open(SUBMISSIONS_PATH, "w", encoding="utf-8") as f:
            json.dump(items, f, indent=2, ensure_ascii=False)
    except OSError:
        pass  # read-only demo deploys: keep the demo working anyway


def _nav(url, label):
    st.markdown(f"[{label}]({url})")


def footer(data):
    site = data["site"]
    cols = st.columns(4)
    with cols[0]:
        st.markdown("#### ABOUT")
        _nav("/", "Home")
        _nav("/About", "About TEDx ICAR-NAARM")
        _nav("/Our_Team", "Our Team")
    with cols[1]:
        st.markdown("#### EXPLORE")
        _nav("/Events", "Events")
        _nav("/Speakers", "Speakers")
        _nav("/Gallery", "Gallery")
        _nav("/Explore_TED", "TED Ecosystem")
    with cols[2]:
        st.markdown("#### CONNECT")
        for s in site["socials"]:
            st.markdown(f"[{s['label']}]({s['url']})")
        st.markdown(f"[Contact Us](mailto:{site['email']})")
        st.markdown(f"[ICAR-NAARM]({site['institution_url']})")
    with cols[3]:
        st.markdown("#### GET INVOLVED")
        _nav("/Contact", "Suggest a Speaker")
        _nav("/Contact", "Join Our Team")
        _nav("/Contact", "Collaborate With Us")
    st.markdown(
        f'<div class="footer"><div class="disclaimer">{data["disclaimer"]} '
        f"Organised independently by the TEDx ICAR-NAARM team.</div></div>",
        unsafe_allow_html=True,
    )
