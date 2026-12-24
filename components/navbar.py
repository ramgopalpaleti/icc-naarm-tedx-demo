"""Sticky top nav bar — visual shell in HTML, links via st.page_link (same-app, same tab)."""
import streamlit as st

from utils.assets import logo_src

_PAGES = [
    ("Home",        "app.py"),
    ("About",       "pages/1_About.py"),
    ("Events",      "pages/2_Events.py"),
    ("Speakers",    "pages/3_Speakers.py"),
    ("Our Team",    "pages/4_Our_Team.py"),
    ("Gallery",     "pages/5_Gallery.py"),
    ("Explore TED", "pages/6_Explore_TED.py"),
    ("Contact",     "pages/7_Contact.py"),
]

_NAV_CSS = """
<style>
/* ── Sticky nav bar shell ───────────────────────────────────────── */
.tedx-nav-shell {
  position: sticky; top: 0; z-index: 999;
  background: rgba(17,17,17,.97);
  backdrop-filter: blur(14px);
  border-bottom: 1px solid rgba(255,255,255,.08);
  padding: 0 32px;
  height: 64px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin: 0 -24px 0 -24px;
}
.nav-logo-txt {
  font-family: 'Manrope', 'Inter', sans-serif;
  font-weight: 800; font-size: 17px; color: #fff;
  display: flex; align-items: center; gap: 10px; white-space: nowrap;
}
.nav-logo-txt img {
  width: 36px; height: 36px; border-radius: 50%;
  background: #fff; padding: 2px; object-fit: contain;
}

/* ── Nav links row ──────────────────────────────────────────────── */
/* Reset the column gap so links pack tightly */
.nav-links-row [data-testid="stHorizontalBlock"] {
  gap: 0 !important;
  align-items: center !important;
}
/* Strip Streamlit's default page-link padding and color */
.nav-links-row [data-testid="stPageLink"] {
  padding: 0 !important;
  margin: 0 !important;
}
.nav-links-row [data-testid="stPageLink"] > a {
  /* Reset blue link color */
  color: rgba(255,255,255,.75) !important;
  font-family: 'Inter', sans-serif !important;
  font-size: 13px !important;
  font-weight: 500 !important;
  white-space: nowrap !important;
  padding: 8px 10px !important;
  border-radius: 8px !important;
  text-decoration: none !important;
  display: inline-block !important;
  transition: color .2s ease, background .2s ease !important;
  line-height: 1 !important;
}
.nav-links-row [data-testid="stPageLink"] > a:hover {
  color: #fff !important;
  background: rgba(255,255,255,.08) !important;
}
/* Last item (Contact) = red CTA pill */
.nav-links-row [data-testid="stPageLink"]:last-child > a {
  background: #E62B1E !important;
  color: #fff !important;
  border-radius: 999px !important;
  font-weight: 700 !important;
  font-size: 12px !important;
  padding: 8px 18px !important;
  letter-spacing: .3px !important;
}
.nav-links-row [data-testid="stPageLink"]:last-child > a:hover {
  background: #B91F19 !important;
}
/* Strip the icon Streamlit adds before page link labels */
.nav-links-row [data-testid="stPageLink"] svg {
  display: none !important;
}
/* The whole nav-links row sits on a dark background, flush with the shell */
.nav-links-row {
  background: rgba(17,17,17,.97);
  margin: -2px -24px 24px -24px !important;
  padding: 10px 32px;
  border-bottom: 1px solid rgba(255,255,255,.08);
  display: flex;
  align-items: center;
}
</style>
"""


def render_navbar(active: str = "Home") -> None:
    logo = logo_src()
    logo_img = (
        f'<img src="{logo}" alt="ICAR-NAARM logo">'
        if logo
        else '<span style="color:#E62B1E;font-size:20px;">&#x25CF;</span>'
    )

    # Dark shell with logo
    st.markdown(
        f'{_NAV_CSS}'
        f'<div class="tedx-nav-shell">'
        f'<div class="nav-logo-txt">{logo_img} TEDx ICAR-NAARM</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    # Nav links as st.page_link in a tight single row
    st.markdown('<div class="nav-links-row">', unsafe_allow_html=True)
    try:
        cols = st.columns([1, 1, 1, 1, 1, 1, 1, 1.4])
        for col, (name, page_file) in zip(cols, _PAGES):
            with col:
                st.page_link(page_file, label=name)
    except Exception:
        # Fallback for AppTest or missing page registry
        links_html = " ".join(
            f'<a href="/{n.replace(" ","_")}" '
            f'style="color:rgba(255,255,255,.75);font-size:13px;font-weight:500;'
            f'padding:8px 10px;border-radius:8px;text-decoration:none;">{n}</a>'
            for n, _ in _PAGES
        )
        st.markdown(links_html, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
