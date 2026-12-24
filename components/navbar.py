"""Sticky top nav bar — visual shell in HTML, links via st.page_link (same-app navigation)."""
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
/* Nav shell */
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
  width: 34px; height: 34px; border-radius: 50%;
  background: #fff; padding: 2px; object-fit: contain;
}
/* Hide the native page-link labels — keep only the click area */
.nav-link-row {
  display: flex; align-items: center; gap: 0;
}
.nav-link-row a[data-testid="stPageLink-NavLink"] {
  display: none !important;
}
/* Style Streamlit's stPageLink as inline nav items */
div[data-testid="stPageLink"] > a {
  color: rgba(255,255,255,.75) !important;
  font-size: 14px !important; font-weight: 500 !important;
  padding: 8px 12px !important; border-radius: 8px !important;
  text-decoration: none !important;
  transition: color .2s, background .2s;
}
div[data-testid="stPageLink"] > a:hover {
  color: #fff !important;
  background: rgba(255,255,255,.08) !important;
}
div[data-testid="stPageLink"]:last-child > a {
  background: #E62B1E !important; color: #fff !important;
  border-radius: 999px !important; font-weight: 700 !important;
  font-size: 13px !important; padding: 9px 20px !important;
}
div[data-testid="stPageLink"]:last-child > a:hover {
  background: #B91F19 !important;
}
/* Row that holds the page-link buttons sits flush under the HTML shell */
.nav-links-container {
  display: flex; flex-direction: row; align-items: center;
  gap: 0; flex-wrap: nowrap;
  margin: -8px -24px 24px -24px;
  padding: 0 32px;
  background: rgba(17,17,17,.97);
  border-bottom: 1px solid rgba(255,255,255,.08);
}
.nav-links-container div[data-testid="stPageLink"] {
  flex: 0 0 auto;
}
/* Merge shell + links into one visual bar on desktop */
@media (min-width: 769px) {
  .tedx-nav-shell { margin-bottom: 0 !important; border-bottom: none !important; }
  .nav-links-container {
    margin-top: -4px;
    padding-top: 0; padding-bottom: 0;
    height: 64px; display: flex; align-items: center;
    border-bottom: 1px solid rgba(255,255,255,.08);
    background: rgba(17,17,17,.97);
  }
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
    # Visual shell (logo + background)
    st.markdown(
        f'{_NAV_CSS}'
        f'<div class="tedx-nav-shell">'
        f'<div class="nav-logo-txt">{logo_img} TEDx ICAR-NAARM</div>'
        f'</div>',
        unsafe_allow_html=True,
    )
    # Actual navigation links — these route inside the app, same tab
    # Guard against AppTest standalone mode where page registry is unavailable
    try:
        cols = st.columns(len(_PAGES))
        for col, (name, page_file) in zip(cols, _PAGES):
            with col:
                st.page_link(page_file, label=name)
    except Exception:
        # Fallback: render plain text links (AppTest or missing page registry)
        links = " &nbsp;|&nbsp; ".join(f'<a href="/{n.replace(" ","_")}" style="color:#ccc;text-decoration:none;">{n}</a>' for n, _ in _PAGES)
        st.markdown(f'<div style="padding:8px 32px;background:#111;border-bottom:1px solid #2a2a2a;">{links}</div>', unsafe_allow_html=True)
