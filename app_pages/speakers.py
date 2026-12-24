"""Speakers page with search and edition filter."""
import streamlit as st

from components.cards import section_header, divider, speaker_card
from components.footer import render_footer
from components.navbar import render_navbar
from utils.data_loader import load_data


def render() -> None:
    data = load_data()
    edition = data["edition"]
    past = data.get("past_editions", [])

    render_navbar("Speakers")

    st.markdown(
        '<div class="tedx-hero" style="min-height:220px;padding:52px;">'
        '<div class="hero-content">'
        '<div class="hero-eyebrow">THE VOICES</div>'
        '<h1 style="font-size:clamp(28px,4vw,48px);">Meet the Voices Behind the Ideas</h1>'
        "</div></div>",
        unsafe_allow_html=True,
    )

    # Build all-editions speaker pool
    all_editions: list[dict] = [{"label": f'Edition {edition.get("number","01")} (Current)',
                                  "speakers": edition.get("speakers", [])}]
    for p in past:
        if p.get("speakers"):
            all_editions.append({"label": f'Edition {p.get("number","?")} — {p.get("year","")}',
                                   "speakers": p["speakers"]})

    # Filters
    fcol1, fcol2 = st.columns([2, 1])
    with fcol1:
        query = st.text_input("🔍 Search speakers", placeholder="Name, topic or designation…")
    with fcol2:
        edition_opts = ["All Editions"] + [e["label"] for e in all_editions]
        selected_ed = st.selectbox("Filter by edition", edition_opts)

    for ed_data in all_editions:
        if selected_ed != "All Editions" and ed_data["label"] != selected_ed:
            continue
        speakers = ed_data["speakers"]
        if query:
            q = query.lower()
            speakers = [
                s for s in speakers
                if q in s.get("name","").lower()
                or q in s.get("topic","").lower()
                or q in s.get("designation","").lower()
                or q in s.get("bio","").lower()
            ]
        if not speakers:
            continue

        section_header("", ed_data["label"])
        cols = st.columns(3)
        for idx, spk in enumerate(speakers):
            with cols[idx % 3]:
                speaker_card(spk)
        divider()

    if all(not e["speakers"] for e in all_editions):
        st.markdown(
            '<div class="dark-band"><h2>Speaker announcements coming soon.</h2>'
            "<p>Speaker profiles will appear here once confirmed for Edition 01.</p></div>",
            unsafe_allow_html=True,
        )

    render_footer(data)
