"""Gallery page with category filter and lightbox-style view."""
import streamlit as st

from components.cards import section_header, divider, gallery_tile
from components.footer import render_footer
from components.navbar import render_navbar
from utils.data_loader import load_data


def render() -> None:
    data = load_data()
    gallery = data.get("gallery", [])

    render_navbar("Gallery")

    st.markdown(
        '<div class="tedx-hero" style="min-height:220px;padding:52px;">'
        '<div class="hero-content">'
        '<div class="hero-eyebrow">THE MOMENTS</div>'
        '<h1 style="font-size:clamp(28px,4vw,48px);">Moments Worth Remembering</h1>'
        "</div></div>",
        unsafe_allow_html=True,
    )

    if not gallery:
        st.markdown(
            '<div class="dark-band"><h2>Gallery coming soon.</h2>'
            "<p>Photographs from Edition 01 will appear here after the event.</p></div>",
            unsafe_allow_html=True,
        )
        render_footer(data)
        return

    categories = ["All"] + sorted({item.get("category","Uncategorised") for item in gallery})
    choice = st.selectbox("Filter by category", categories)

    shown = gallery if choice == "All" else [
        item for item in gallery if item.get("category") == choice
    ]

    section_header("", f"{len(shown)} photographs")
    cols = st.columns(3)
    for idx, item in enumerate(shown):
        with cols[idx % 3]:
            gallery_tile(item)
            if item.get("image"):
                with st.expander(f"View: {item.get('title','')}"):
                    from utils.assets import img_src
                    src = img_src(item["image"])
                    if src:
                        st.markdown(
                            f'<img src="{src}" alt="{item.get("title","")}" style="width:100%;border-radius:12px;">',
                            unsafe_allow_html=True,
                        )

    divider()
    section_header("", "Videos")
    st.info("Event films and published talks will be embedded here as they release.")

    render_footer(data)
