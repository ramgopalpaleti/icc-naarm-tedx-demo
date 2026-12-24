"""Premium multi-column footer — internal links via st.page_link, external via markdown."""
import streamlit as st


def render_footer(data: dict) -> None:
    site = data.get("site", {})
    disc = data.get("disclaimer", "This TEDx event is operated under license from TED.")
    socials = site.get("socials", [])

    # Dark footer shell
    st.markdown(
        """
        <div class="tedx-footer">
          <div class="footer-brand">TEDx ICAR&#8209;NAARM</div>
          <p class="footer-desc">
            An independently organised TEDx event at ICAR-NAARM, Hyderabad,
            bringing together ideas worth spreading.
          </p>
          <hr>
        </div>
        <style>
        /* Footer link columns */
        .footer-col-wrap {
          display: grid;
          grid-template-columns: 1fr 1fr 1fr 1fr;
          gap: 32px;
          background: #111; padding: 0 40px 32px 40px; border-radius: 0 0 24px 24px;
          margin-top: -2px;
        }
        .footer-col h4 {
          font-size:11px; font-weight:700; letter-spacing:2px; text-transform:uppercase;
          color: rgba(255,255,255,.35); margin:0 0 10px 0;
        }
        .footer-col div[data-testid="stPageLink"] > a {
          color: #ccc !important; font-size:13px !important;
          text-decoration:none !important; display:block !important;
          margin-bottom: 6px !important; padding: 0 !important;
          transition: color .2s;
        }
        .footer-col div[data-testid="stPageLink"] > a:hover { color: #E62B1E !important; }
        .footer-bottom {
          display:flex; justify-content:space-between; align-items:center;
          flex-wrap:wrap; gap:12px;
          background:#111; padding:16px 40px 24px; border-radius:0 0 24px 24px;
        }
        .footer-bottom p { font-size:12px; color:#555; margin:0; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    # Footer link columns using st.page_link
    c1, c2, c3, c4 = st.columns(4)
    try:
        with c1:
            st.markdown('<div style="background:#111;padding:0;"><h4 style="font-size:11px;font-weight:700;letter-spacing:2px;text-transform:uppercase;color:rgba(255,255,255,.35);margin:0 0 10px 0;">ABOUT</h4></div>', unsafe_allow_html=True)
            st.page_link("app.py",             label="Home")
            st.page_link("pages/1_About.py",   label="About TEDx ICAR-NAARM")
            st.page_link("pages/4_Our_Team.py",label="Our Team")
        with c2:
            st.markdown('<h4 style="font-size:11px;font-weight:700;letter-spacing:2px;text-transform:uppercase;color:rgba(255,255,255,.35);margin:0 0 10px 0;">EXPLORE</h4>', unsafe_allow_html=True)
            st.page_link("pages/2_Events.py",    label="Events")
            st.page_link("pages/3_Speakers.py",  label="Speakers")
            st.page_link("pages/5_Gallery.py",   label="Gallery")
            st.page_link("pages/6_Explore_TED.py", label="TED Ecosystem")
        with c3:
            st.markdown('<h4 style="font-size:11px;font-weight:700;letter-spacing:2px;text-transform:uppercase;color:rgba(255,255,255,.35);margin:0 0 10px 0;">CONNECT</h4>', unsafe_allow_html=True)
            for s in socials:
                st.markdown(f"[{s['label']}]({s['url']})")
            st.markdown(f"[Contact Us](mailto:{site.get('email','')})")
            st.markdown(f"[ICAR-NAARM]({site.get('institution_url','https://www.naarm.org.in/')})")
        with c4:
            st.markdown('<h4 style="font-size:11px;font-weight:700;letter-spacing:2px;text-transform:uppercase;color:rgba(255,255,255,.35);margin:0 0 10px 0;">GET INVOLVED</h4>', unsafe_allow_html=True)
            st.page_link("pages/7_Contact.py", label="Suggest a Speaker")
            st.page_link("pages/7_Contact.py", label="Join Our Team")
            st.page_link("pages/7_Contact.py", label="Collaborate With Us")
    except Exception:
        # Fallback for AppTest or missing page registry
        with c3:
            st.markdown('<h4 style="font-size:11px;color:rgba(255,255,255,.35);letter-spacing:2px;text-transform:uppercase;margin:0 0 10px 0;">CONNECT</h4>', unsafe_allow_html=True)
            for s in socials:
                st.markdown(f"[{s['label']}]({s['url']})")

    st.markdown(
        f'<div class="footer-bottom">'
        f'<p>© 2027 TEDx ICAR-NAARM. All rights reserved.</p>'
        f'<p class="disclaimer" style="font-size:11px;color:#555;max-width:600px;">'
        f'{disc} Organised independently by the TEDx ICAR-NAARM team.</p>'
        f'</div>',
        unsafe_allow_html=True,
    )
