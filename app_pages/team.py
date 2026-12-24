"""Our Team page: seven categories in a fixed order.

People come only from data.json -> "team". A category with no confirmed
members shows an honest "to be announced" state, never invented people.
"""
from __future__ import annotations

import html
import re

import streamlit as st

from components.footer import render_footer
from components.navbar import render_navbar
from components.ui import image, load_css, page_button, show
from utils.data_loader import load_data

CATEGORIES = [
    "Organising Committee",
    "Core Team",
    "Curation and Speaker Relations",
    "Design and Media",
    "Marketing and Outreach",
    "Operations and Logistics",
    "Volunteers",
]


def _e(v: object) -> str:
    return html.escape(str(v or ""), quote=True)


def _anchor(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def _member_card(m: dict, key: str) -> None:
    with st.container(key=f"person_{key}"):
        show(image(m.get("image", ""), f"Photo of {m['name']}", ratio="4x5", mono=True,
                   placeholder="Photo coming soon")
             + '<div class="pc-body">'
             + f'<p class="pc-name">{_e(m["name"])}</p>'
             + (f'<p class="pc-role">{_e(m["role"])}</p>' if m.get("role") else "")
             + (f'<p class="pc-bio">{_e(m["intro"])}</p>' if m.get("intro") else "")
             + "</div>")


def render() -> None:
    data = load_data()
    groups = {g["group"]: g for g in data.get("team", [])}
    ordered = [groups.get(c, {"group": c, "description": "", "members": []}) for c in CATEGORIES]
    ordered += [g for name, g in groups.items() if name not in CATEGORIES]  # extra groups go last

    load_css("inner.css")
    load_css("people.css")
    render_navbar("Our Team")

    with st.container(key="inner_page"):
        with st.container(key="sec_hero"):
            index = "".join(f'<a href="#{_anchor(g["group"])}" target="_self">{_e(g["group"])}</a>' for g in ordered)
            show('<p class="pg-eyebrow">Our team</p>'
                 '<h1 class="pg-title">The People <span class="hl">Behind the Platform.</span></h1>'
                 '<p class="pg-lead">Students, researchers and staff of ICAR-NAARM who bring each edition to life.</p>'
                 f'<div class="team-index">{index}</div>')

        for i, g in enumerate(ordered, start=1):
            tone = "sec_alt_" if i % 2 == 0 else "sec_"
            with st.container(key=f"{tone}team_{i}"):
                members = g["members"]
                count = f"{len(members)} member{'s' if len(members) != 1 else ''}" if members else "To be announced"
                show(f'<div class="team-head" id="{_anchor(g["group"])}"><div>'
                     f'<div class="chapter"><b>{i:02d}</b><span>{count}</span></div>'
                     f'<h2 class="ds-h2">{_e(g["group"])}</h2></div>'
                     + (f'<p>{_e(g["description"])}</p>' if g.get("description") else "")
                     + "</div>")
                if members:
                    cols = st.columns(4, gap="medium")
                    for j, m in enumerate(members):
                        with cols[j % 4]:
                            _member_card(m, f"t{i}_{j}")
                else:
                    show('<div class="empty"><b>Team to be announced</b> '
                         "Members of this team will be introduced here once confirmed.</div>")

        with st.container(key="sec_dark_join"):
            show('<p class="ds-eyebrow">Join us</p><h2 class="ds-h2">Want to help build the next edition?</h2>'
                 '<p class="ds-lead">We welcome volunteers across curation, design, outreach and operations.</p>')
            page_button("Join Our Team", "pages/7_Contact.py", "team_join", "p", query_params={"form": "team"})

    render_footer(data)
