"""Gallery: masonry grid, category + edition filters, lightbox, videos.

Sources (merged, nothing invented):
- data.json -> "gallery"            items: {image|url, title/caption, category, edition, size, type}
- content/editions.json -> photos/videos of each edition
A missing image file becomes a clearly marked placeholder tile.
"""
from __future__ import annotations

import html
import logging

import streamlit as st

from components.footer import render_footer
from components.navbar import render_navbar
from components.ui import load_css, page_button, show
from utils.assets import img_src, sample_credit, sample_label, sample_tag
from utils.data_loader import load_data

log = logging.getLogger("tedx.gallery")

CATEGORIES = [
    "On the TEDx Stage",
    "Meet the Speakers",
    "Behind the Scenes",
    "Audience and Community",
    "Performances and Activities",
    "Event Highlights",
]
ALL_CATS, ALL_EDS = "All moments", "All editions"
SHAPES = ["tall", "wide", "square", "wide", "tall", "square"]  # rhythm when no size is given
STATE_IDX, STATE_IDS = "gal_idx", "gal_ids"


def _e(v: object) -> str:
    return html.escape(str(v or ""), quote=True)


# ── Data ─────────────────────────────────────────────────────────────────────

def collect_media(data: dict) -> tuple[list[dict], list[dict]]:
    """Return (photos, videos), each item normalised and never missing a key."""
    ed_numbers = {e["id"]: e["number"] for e in data.get("editions", [])}
    raw: list[dict] = []
    for g in data.get("gallery", []):
        if isinstance(g, dict):
            raw.append(dict(g))
    for ed in data.get("editions", []):
        for p in ed.get("photos", []):
            raw.append({**p, "edition": ed["id"], "category": p.get("category") or "Event Highlights"})
        for v in ed.get("videos", []):
            raw.append({**v, "type": "video", "edition": ed["id"], "category": v.get("category") or "Event Highlights"})

    photos, videos = [], []
    for i, item in enumerate(raw):
        kind = "video" if item.get("type") == "video" or (item.get("url") and not item.get("image")) else "photo"
        cat = item.get("category") if item.get("category") in CATEGORIES else "Event Highlights"
        ed = str(item.get("edition") or "")
        norm = {
            "id": f"m{i}",
            "kind": kind,
            "image": item.get("image", ""),
            "url": item.get("url", ""),
            "caption": item.get("caption") or item.get("title") or "",
            "category": cat,
            "edition": ed,
            "edition_label": f"Edition {ed_numbers.get(ed, ed)}" if ed else "",
            "size": item.get("size") if item.get("size") in ("tall", "wide", "square") else "",
        }
        if kind == "video":
            if norm["url"]:
                videos.append(norm)
            else:
                log.warning("gallery item %d is a video without url — skipped", i)
        else:
            norm["src"] = img_src(norm["image"])
            if norm["image"] and not norm["src"]:
                log.info("gallery: image file missing (%s) — placeholder shown", norm["image"])
            photos.append(norm)
    return photos, videos


# ── Lightbox ─────────────────────────────────────────────────────────────────

@st.dialog("Gallery", width="large")
def _lightbox(items_by_id: dict) -> None:
    ids = st.session_state.get(STATE_IDS, [])
    if not ids:
        st.write("No photo selected.")
        return
    idx = st.session_state.get(STATE_IDX, 0) % len(ids)
    item = items_by_id.get(ids[idx])
    if item is None:
        st.write("This photo is no longer available.")
        return

    with st.container(key="lightbox"):
        if item["src"]:
            stage = f'<img src="{item["src"]}" alt="{_e(item["caption"] or item["category"])}">'
        else:
            stage = ('<div class="lb-ph"><b>Placeholder</b>'
                     f'Photo for “{_e(item["caption"] or item["category"])}” has not been added yet.</div>')
        show(f'<div class="lb-stage">{stage}</div>')
        sub = " · ".join(x for x in (item["category"], item["edition_label"]) if x)
        credit = sample_credit(item["image"])
        credit_html = ""
        if credit:
            credit_html = (f'<p class="lb-sub">{_e(sample_label(credit)[1].rstrip("."))} — '
                           f'{_e(credit.get("creator"))} · {_e(credit.get("license"))} · '
                           f'<a href="{_e(credit.get("page_url"))}" target="_blank" rel="noopener">'
                           f'{_e(credit.get("source"))} ↗</a></p>')
        show('<div class="lb-meta"><div>'
             f'<p class="lb-cap">{_e(item["caption"] or item["category"])}</p>'
             f'<p class="lb-sub">{_e(sub)}</p>{credit_html}</div>'
             f'<p class="lb-count">{idx + 1} / {len(ids)}</p></div>')
        with st.container(key="lb_nav", horizontal=True, horizontal_alignment="distribute"):
            if st.button("← Previous", key="lb_prev", disabled=len(ids) < 2):
                st.session_state[STATE_IDX] = (idx - 1) % len(ids)
                st.rerun(scope="fragment")
            if st.button("Next →", key="lb_next", disabled=len(ids) < 2):
                st.session_state[STATE_IDX] = (idx + 1) % len(ids)
                st.rerun(scope="fragment")


# ── Page ─────────────────────────────────────────────────────────────────────

def _tile(item: dict, shape: str, idx: int, ids: list[str], items_by_id: dict) -> None:
    label = item["caption"] or item["category"]
    with st.container(key=f"gtile_{item['id']}"):
        if item["src"]:
            show(f'<div class="gtile {shape}"><img src="{item["src"]}" alt="{_e(label)}" loading="lazy" decoding="async">'
                 f'{sample_tag(item["image"])}<span class="expand" aria-hidden="true">⤢</span>'
                 f'<div class="cap"><span>{_e(item["category"])}</span>{_e(item["caption"])}</div></div>')
        else:
            show(f'<div class="gtile {shape} ph"><span class="ds-tag ds-tag--accent ph-label">Placeholder</span>'
                 '<div class="ph-text">Photo coming soon</div>'
                 f'<div class="cap"><span>{_e(item["category"])}</span>{_e(item["caption"])}</div></div>')
        if st.button(f"View {label}", key=f"open_{item['id']}"):
            st.session_state[STATE_IDS] = ids
            st.session_state[STATE_IDX] = idx
            _lightbox(items_by_id)


def render() -> None:
    data = load_data()
    photos, videos = collect_media(data)
    items_by_id = {p["id"]: p for p in photos}

    load_css("inner.css")
    load_css("gallery.css")
    render_navbar("Gallery")

    with st.container(key="inner_page"):
        with st.container(key="sec_hero"):
            real = sum(1 for p in photos if p["src"])
            lead = (f"{real} photographs from the TEDx ICAR-NAARM stage, the audience and everything in between."
                    if real else "Photographs from Edition 01 will appear here after the event.")
            show('<p class="pg-eyebrow">Gallery</p>'
                 '<h1 class="pg-title">Moments Worth <span class="hl">Remembering.</span></h1>'
                 f'<p class="pg-lead">{_e(lead)}</p>')

        if not photos and not videos:
            with st.container(key="sec_gempty"):
                show('<div class="empty"><b>The gallery is empty for now</b> '
                     "Photos and videos will be added after each edition.</div>")
                page_button("Explore Our Event", "pages/2_Events.py", "gal_events", "p")
            render_footer(data)
            return

        # Filters
        with st.container(key="sec_gfilters"):
            editions = sorted({p["edition_label"] for p in photos + videos if p["edition_label"]}, reverse=True)
            f1, f2 = st.columns([3, 1], gap="medium", vertical_alignment="bottom")
            with f1:
                cat = st.pills("Category", [ALL_CATS] + CATEGORIES, default=ALL_CATS, key="gal_cat")
            with f2:
                ed = st.selectbox("Edition", [ALL_EDS] + editions, key="gal_ed") if editions else ALL_EDS
            cat = cat or ALL_CATS

            def keep(p: dict) -> bool:
                return (cat == ALL_CATS or p["category"] == cat) and (ed == ALL_EDS or p["edition_label"] == ed)

            shown, shown_v = [p for p in photos if keep(p)], [v for v in videos if keep(v)]
            placeholders = sum(1 for p in shown if not p["src"])
            note = f" · {placeholders} placeholder{'s' if placeholders != 1 else ''}" if placeholders else ""
            show(f'<p class="g-count">{len(shown)} photo{"s" if len(shown) != 1 else ""}'
                 f' · {len(shown_v)} video{"s" if len(shown_v) != 1 else ""}{note}</p>')

        # Masonry grid
        with st.container(key="sec_grid"):
            if not shown:
                show('<div class="empty"><b>No photos here yet</b> Try another category or edition.</div>')
            else:
                ids = [p["id"] for p in shown]
                cols = st.columns(3, gap="small")
                for i, p in enumerate(shown):
                    shape = p["size"] or SHAPES[i % len(SHAPES)]
                    with cols[i % 3]:
                        _tile(p, shape, i, ids, items_by_id)

        # Videos
        if shown_v:
            with st.container(key="sec_alt_videos"):
                show('<p class="ds-eyebrow">Watch</p><h2 class="ds-h2">Videos</h2>')
                cols = st.columns(2, gap="medium")
                for i, v in enumerate(shown_v):
                    with cols[i % 2]:
                        try:
                            st.video(v["url"])
                        except Exception as exc:  # a bad URL must not break the page
                            log.warning("video failed %s: %s", v["url"], exc)
                            show(f'<a class="ds-link" href="{_e(v["url"])}" target="_blank" rel="noopener">Watch video ↗</a>')
                        if v["caption"]:
                            show(f'<p class="vid-cap">{_e(v["caption"])}</p>')

    render_footer(data)
