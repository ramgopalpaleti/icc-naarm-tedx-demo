"""Premium multi-column footer."""
import streamlit as st


def render_footer(data: dict) -> None:
    site = data.get("site", {})
    disc = data.get("disclaimer", "This TEDx event is operated under license from TED.")
    socials = site.get("socials", [])
    social_links = "".join(f'<a href="{s["url"]}">{s["label"]}</a>' for s in socials)

    st.markdown(
        f"""
        <div class="tedx-footer">
          <div style="display:grid;grid-template-columns:2fr 1fr 1fr 1fr 1fr;gap:40px;flex-wrap:wrap;">
            <div>
              <div class="footer-brand">TEDx ICAR&#8209;NAARM</div>
              <p class="footer-desc">
                An independently organised TEDx event at ICAR-NAARM, Hyderabad,
                bringing together ideas worth spreading.
              </p>
            </div>
            <div>
              <h4>ABOUT</h4>
              <a href="/">Home</a>
              <a href="/About">About TED / TEDx</a>
              <a href="/About">About ICAR-NAARM</a>
              <a href="/Our_Team">Our Team</a>
            </div>
            <div>
              <h4>EXPLORE</h4>
              <a href="/Events">Events</a>
              <a href="/Speakers">Speakers</a>
              <a href="/Gallery">Gallery</a>
              <a href="/Explore_TED">TED Ecosystem</a>
            </div>
            <div>
              <h4>CONNECT</h4>
              {social_links}
              <a href="mailto:{site.get('email','')}">Contact Us</a>
              <a href="{site.get('institution_url','https://www.naarm.org.in/')}" target="_blank">ICAR-NAARM</a>
            </div>
            <div>
              <h4>GET INVOLVED</h4>
              <a href="/Contact">Suggest a Speaker</a>
              <a href="/Contact">Join Our Team</a>
              <a href="/Contact">Collaborate With Us</a>
              <a href="/Contact">General Enquiries</a>
            </div>
          </div>
          <hr>
          <div class="footer-bottom">
            <p>© 2027 TEDx ICAR-NAARM. All rights reserved.</p>
            <p class="disclaimer">{disc} Organised independently by the TEDx ICAR-NAARM team.</p>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
