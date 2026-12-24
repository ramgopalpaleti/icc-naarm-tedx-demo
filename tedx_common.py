"""Shared helpers for the TEDx ICAR-NAARM demo site."""
import base64
import json
import os

import streamlit as st

BASE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(BASE, "assets")
DATA_PATH = os.path.join(BASE, "data.json")
SUBMISSIONS_PATH = os.path.join(BASE, "submissions.json")

RED = "#E62B1F"
INK = "#101014"

_CSS_TEMPLATE = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;600;800&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
h1, h2, h3, .section-title { font-family: 'Space Grotesk', 'Inter', sans-serif; }

section[data-testid="stSidebar"] {
  background: linear-gradient(180deg, __INK__ 0%, #1c1c22 100%);
  border-right: 1px solid #2a2a32;
}
section[data-testid="stSidebar"] * { color: #eee !important; }
section[data-testid="stSidebar"] a { color: #ff7a63 !important; }

/* Hero with slow animated gradient + red glow */
.hero {
  position: relative; overflow: hidden;
  background: radial-gradient(120% 140% at 85% 10%, rgba(230,43,31,.45), transparent 55%),
              linear-gradient(135deg, __INK__ 0%, #191921 55%, #23232c 100%);
  border-radius: 22px; padding: 72px 52px; margin-bottom: 26px; color: #fff;
  border: 1px solid rgba(255,255,255,.08);
}
.hero::after {
  content: ""; position: absolute; inset: -40%;
  background: conic-gradient(from 0deg, transparent 0 70%, rgba(230,43,31,.18) 85%, transparent 100%);
  animation: spin 14s linear infinite; pointer-events: none;
}
@keyframes spin { to { transform: rotate(360deg); } }
.hero h1 { color: #fff; font-size: 54px; font-weight: 700; margin: 0 0 10px 0; letter-spacing: -1px; }
.hero p { color: #d8d8de; font-size: 20px; max-width: 780px; position: relative; }
.hero .chip {
  display: inline-block; background: __RED__; color: #fff; padding: 5px 16px;
  border-radius: 999px; font-size: 12px; font-weight: 700; letter-spacing: 3px;
  text-transform: uppercase; margin-bottom: 18px; position: relative;
}

/* Theme ticker */
.ticker { background: __RED__; color: #fff; border-radius: 12px; overflow: hidden; margin-bottom: 26px; }
.ticker .track {
  display: inline-block; white-space: nowrap; padding: 9px 0;
  font-family: 'Space Grotesk', sans-serif; font-weight: 700; letter-spacing: 4px;
  font-size: 13px; text-transform: uppercase;
  animation: slide 22s linear infinite;
}
@keyframes slide { from { transform: translateX(0); } to { transform: translateX(-50%); } }

/* Stat chips */
.stats { display: flex; gap: 14px; flex-wrap: wrap; margin: 6px 0 10px 0; }
.stat {
  flex: 1 1 150px; background: #fff; border: 1px solid #ececf0; border-radius: 16px;
  padding: 16px 20px; box-shadow: 0 6px 18px rgba(16,16,20,.05);
}
.stat b { display: block; font-family: 'Space Grotesk'; font-size: 30px; color: __RED__; }
.stat span { color: #666; font-size: 13px; letter-spacing: 1px; text-transform: uppercase; }

.section-title { font-size: 32px; font-weight: 700; margin: 40px 0 6px 0; letter-spacing: -.5px; }
.section-sub { color: #6a6a72; margin-bottom: 18px; font-size: 15px; }

/* Bento cards */
.card {
  position: relative; border: 1px solid #ececf0; border-radius: 16px; padding: 20px;
  background: #fff; transition: transform .25s ease, box-shadow .25s ease;
  box-shadow: 0 4px 14px rgba(16,16,20,.04);
}
.card::before {
  content: ""; position: absolute; top: 0; left: 20px; right: 20px; height: 3px;
  border-radius: 0 0 4px 4px; background: linear-gradient(90deg, __RED__, #ff9a8d);
  opacity: 0; transition: opacity .25s ease;
}
.card:hover { transform: translateY(-4px); box-shadow: 0 14px 30px rgba(16,16,20,.10); }
.card:hover::before { opacity: 1; }
.card h3 { margin: 0 0 6px 0; font-size: 18px; }
.card p { color: #555; font-size: 14px; margin: 0; }

.avatar {
  width: 100%; border-radius: 14px; aspect-ratio: 1; object-fit: cover;
  margin-bottom: 12px; background: #f2f2f5;
}
.avatar-fallback {
  width: 100%; border-radius: 14px; aspect-ratio: 1; margin-bottom: 12px;
  background: radial-gradient(120% 120% at 30% 20%, __RED__ 0%, #7a1710 45%, __INK__ 100%);
  color: #fff; display: flex; align-items: center; justify-content: center;
  font-family: 'Space Grotesk'; font-size: 36px; font-weight: 700;
}

/* Poster frame */
.poster-frame {
  border-radius: 18px; overflow: hidden; border: 1px solid #ececf0;
  box-shadow: 0 18px 40px rgba(16,16,20,.14); background: #fff; padding: 10px;
}
.poster-frame img { width: 100%; border-radius: 12px; display: block; }
.poster-frame .ph {
  aspect-ratio: 3/4; display: flex; align-items: center; justify-content: center;
  color: #9a9aa2; font-size: 14px; text-align: center; padding: 20px;
  background: repeating-linear-gradient(45deg, #f6f6f8, #f6f6f8 14px, #efeff2 14px, #efeff2 28px);
}

/* Photo tiles */
.photo-tile {
  border-radius: 14px; aspect-ratio: 4/3; overflow: hidden; position: relative;
  background: repeating-linear-gradient(45deg, #f6f6f8, #f6f6f8 14px, #efeff2 14px, #efeff2 28px);
  display: flex; align-items: center; justify-content: center;
  color: #9a9aa2; font-size: 13px; text-align: center; padding: 10px;
}
.photo-tile img { width: 100%; height: 100%; object-fit: cover; }

/* Schedule timeline */
.timeline { list-style: none; padding: 0; margin: 0; }
.timeline li {
  display: flex; gap: 16px; padding: 10px 0; border-left: 2px solid #ececf0;
  padding-left: 18px; margin-left: 6px; position: relative;
}
.timeline li::before {
  content: ""; position: absolute; left: -7px; top: 16px; width: 12px; height: 12px;
  border-radius: 50%; background: __RED__; box-shadow: 0 0 0 4px rgba(230,43,31,.15);
}
.timeline b { font-family: 'Space Grotesk'; color: __INK__; min-width: 64px; }

.footer {
  margin-top: 56px; padding: 32px 24px; background: __INK__; border-radius: 18px; color: #c9c9d0;
}
.footer h4 { color: #fff; font-size: 12px; letter-spacing: 2px; text-transform: uppercase; }
.footer a { color: #ff7a63; text-decoration: none; }
.footer .disclaimer {
  border-top: 1px solid #2c2c34; margin-top: 20px; padding-top: 14px; font-size: 12px; color: #9a9aa2;
}
div[data-testid="stForm"] { border: 1px solid #e6e6ec; border-radius: 16px; padding: 22px; }
.stTabs [data-baseweb="tab"] { font-family: 'Space Grotesk'; }
</style>
"""

CSS = _CSS_TEMPLATE.replace("__RED__", RED).replace("__INK__", INK)


_DEFAULTS = {
    "stats": [
        {"label": "Speakers", "value": "03"},
        {"label": "Edition", "value": "01"},
        {"label": "Talk Hours", "value": "4"},
        {"label": "Campus Est.", "value": "1976"},
        {"label": "Ideas", "value": "\u221e"},
    ],
    "past_editions": [],
    "institution": {
        "full_name": "ICAR - National Academy of Agricultural Research Management",
        "short_name": "ICAR-NAARM",
        "city": "Rajendranagar, Hyderabad, Telangana",
        "established": "1976",
        "url": "https://www.naarm.org.in/",
        "blurb": (
            "The national academy of the Indian Council of Agricultural Research, "
            "dedicated to strengthening agricultural research management, leadership "
            "and policy across India. TEDx ICAR-NAARM grows out of this environment "
            "of research, learning and innovation."
        ),
    },
}


@st.cache_data
def load_data():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        raw = json.load(f)
    # Merge top-level defaults so new keys never KeyError on an old deploy
    for k, v in _DEFAULTS.items():
        raw.setdefault(k, v)
    return raw


def _img_src(image):
    """http(s) URL passes through; local path under assets/ becomes a data URI."""
    if not image:
        return ""
    if image.startswith(("http://", "https://", "data:")):
        return image
    path = image if os.path.isabs(image) else os.path.join(BASE, image)
    if os.path.exists(path):
        with open(path, "rb") as f:
            return "data:image/jpeg;base64," + base64.b64encode(f.read()).decode()
    return ""


def boot(title):
    st.set_page_config(
        page_title=f"{title} | TEDx ICAR-NAARM",
        page_icon="\U0001F534",
        layout="wide",
    )
    st.markdown(CSS, unsafe_allow_html=True)
    # Sidebar logo
    logo_src = _img_src("assets/icar_naarm_logo.png")
    if logo_src:
        st.sidebar.markdown(
            f'<div style="text-align:center;padding:20px 10px 8px 10px;">'
            f'<img src="{logo_src}" alt="ICAR-NAARM logo" '
            'style="width:90px;border-radius:50%;background:#fff;padding:5px;">'
            "</div>",
            unsafe_allow_html=True,
        )
    st.sidebar.markdown(
        '<p style="text-align:center;font-family:\'Space Grotesk\',sans-serif;'
        'font-size:12px;letter-spacing:2px;text-transform:uppercase;color:#9a9aa2;'
        'margin:0 0 16px 0;">TEDx ICAR-NAARM</p>',
        unsafe_allow_html=True,
    )


def hero(chip, headline, text):
    st.markdown(
        f'<div class="hero"><span class="chip">{chip}</span>'
        f"<h1>{headline}</h1><p>{text}</p></div>",
        unsafe_allow_html=True,
    )


def ticker(words):
    run = " &nbsp;•&nbsp; ".join(list(words) + list(words))
    st.markdown(
        f'<div class="ticker"><div class="track">{run}</div></div>',
        unsafe_allow_html=True,
    )


def stat_row(items):
    chips = "".join(f'<div class="stat"><b>{v}</b><span>{k}</span></div>' for k, v in items)
    st.markdown(f'<div class="stats">{chips}</div>', unsafe_allow_html=True)


def section_title(title, sub=""):
    st.markdown(f'<p class="section-title">{title}</p>', unsafe_allow_html=True)
    if sub:
        st.markdown(f'<p class="section-sub">{sub}</p>', unsafe_allow_html=True)


def person_card(name, role, intro, image=""):
    src = _img_src(image)
    initials = "".join(w[0] for w in name.split()[:2]).upper() or "?"
    media = f'<img class="avatar" src="{src}" alt="{name}">' if src else (
        f'<div class="avatar-fallback">{initials}</div>'
    )
    st.markdown(
        f'<div class="card">{media}<h3>{name}</h3><p><b>{role}</b></p>'
        f"<p>{intro}</p></div>",
        unsafe_allow_html=True,
    )


def poster(image="", caption="Event poster"):
    src = _img_src(image)
    inner = f'<img src="{src}" alt="{caption}">' if src else (
        f'<div class="ph">Drop the edition poster at<br><code>assets/posters/edition01.jpg</code></div>'
    )
    st.markdown(f'<div class="poster-frame">{inner}</div>', unsafe_allow_html=True)


def tile(title, subtitle="", image=""):
    src = _img_src(image)
    inner = f'<img src="{src}" alt="{title}">' if src else f"{title}<br>{subtitle}"
    label = f'<div style="position:absolute;left:10px;bottom:10px;background:rgba(16,16,20,.75);color:#fff;padding:4px 10px;border-radius:8px;font-size:12px;">{title}</div>' if src else ""
    st.markdown(
        f'<div class="photo-tile">{inner}{label}</div>',
        unsafe_allow_html=True,
    )


def link_card(title, desc, url):
    st.markdown(
        f'<div class="card"><h3>{title}</h3><p>{desc}</p></div>',
        unsafe_allow_html=True,
    )
    st.markdown(f"🔗 [Explore]({url})")


def campus_card(inst):
    logo_src = _img_src("assets/icar_naarm_logo.png")
    if logo_src:
        crest = (
            f'<img src="{logo_src}" alt="ICAR-NAARM logo" '
            'style="width:118px;height:118px;border-radius:50%;object-fit:contain;'
            'background:#fff;padding:6px;box-shadow:0 2px 12px rgba(16,16,20,.18);">'
        )
    else:
        crest = (
            '<div style="min-width:118px;height:118px;border-radius:50%;flex:0 0 118px;'
            f"background:radial-gradient(120% 120% at 30% 20%, {RED} 0%, #7a1710 45%, {INK} 100%);"
            "display:flex;align-items:center;justify-content:center;text-align:center;"
            "color:#fff;font-family:'Space Grotesk',sans-serif;font-weight:700;font-size:17px;"
            'line-height:1.35;">ICAR<br>NAARM</div>'
        )
    st.markdown(
        f'<div class="card" style="display:flex;gap:22px;align-items:center;">'
        f'<div style="flex:0 0 118px;">{crest}</div>'
        f'<div><h3>{inst["full_name"]}</h3><p>{inst["blurb"]}</p>'
        f'<p style="margin-top:8px;"><b>{inst["city"]}</b> &nbsp;|&nbsp; Since {inst["established"]}</p></div></div>',
        unsafe_allow_html=True,
    )


def map_embed(query, height=280):
    q = query.replace(" ", "+")
    st.markdown(
        f'<iframe src="https://maps.google.com/maps?q={q}&output=embed" '
        f'style="width:100%;height:{height}px;border:0;border-radius:16px;" '
        'loading="lazy" title="Venue map"></iframe>',
        unsafe_allow_html=True,
    )


def timeline(rows):
    items = "".join(f"<li><b>{r['time']}</b><span>{r['item']}</span></li>" for r in rows)
    st.markdown(f'<ul class="timeline">{items}</ul>', unsafe_allow_html=True)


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
