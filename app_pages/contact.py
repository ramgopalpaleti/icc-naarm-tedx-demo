"""Contact / Get Involved page with four validated forms."""
import streamlit as st

from components.cards import section_header, divider, campus_card, map_embed
from components.footer import render_footer
from components.navbar import render_navbar
from utils.data_loader import load_data, save_submission
from utils.validators import required, email, collect_errors

def _report(ok: bool, msg: str, site: dict) -> None:
    """Show success only when the entry was really stored."""
    if ok:
        st.success(msg)
    else:
        mail = site.get("email", "")
        st.warning(
            "We could not store your entry on this demo server. "
            f"Please email it to {mail} so it is not lost."
        )


def render() -> None:
    data = load_data()
    site = data.get("site", {})

    render_navbar("Contact")

    st.markdown(
        '<div class="tedx-hero" style="min-height:220px;padding:52px;">'
        '<div class="hero-content">'
        '<div class="hero-eyebrow">GET INVOLVED</div>'
        '<h1 style="font-size:clamp(28px,4vw,48px);">Let\'s Build Ideas Together</h1>'
        "</div></div>",
        unsafe_allow_html=True,
    )

    tabs = st.tabs(["💡 Suggest a Speaker", "🤝 Join Our Team", "🌐 Collaborate", "✉️ General Enquiry"])

    # ── Suggest a Speaker ─────────────────────────────────────────
    with tabs[0]:
        section_header("", "Suggest a Speaker", "Know someone with a remarkable story or idea?")
        st.caption("Submitting a nomination does not guarantee selection.")
        with st.form("form_speaker", clear_on_submit=True):
            s_name = st.text_input("Speaker's full name *")
            s_bg   = st.text_input("Professional background *")
            s_area = st.text_input("Area of expertise *")
            s_topic= st.text_input("Suggested idea or topic *")
            s_why  = st.text_area("Why should they speak at TEDx ICAR-NAARM? *")
            s_links= st.text_input("Supporting links (profile, articles, videos)")
            s_your_name  = st.text_input("Your name *")
            s_your_email = st.text_input("Your email *")
            submitted = st.form_submit_button("Submit Nomination →", use_container_width=True)
            if submitted:
                errs = collect_errors(
                    required(s_name,"Speaker name"), required(s_bg,"Background"),
                    required(s_area,"Expertise"), required(s_topic,"Topic"),
                    required(s_why,"Reason"), required(s_your_name,"Your name"),
                    email(s_your_email),
                )
                if errs:
                    for e in errs:
                        st.error(e)
                else:
                    ok = save_submission("speaker", {
                        "speaker_name":s_name,"background":s_bg,"area":s_area,
                        "topic":s_topic,"reason":s_why,"links":s_links,
                        "your_name":s_your_name,"your_email":s_your_email,
                    })
                    _report(ok, "Thank you! Your nomination has been recorded. We review all nominations carefully.", site)

    # ── Join Our Team ─────────────────────────────────────────────
    with tabs[1]:
        section_header("", "Join Our Team", "Be part of the team that makes it happen.")
        with st.form("form_join", clear_on_submit=True):
            j_name  = st.text_input("Your full name *")
            j_email = st.text_input("Email address *")
            j_phone = st.text_input("Phone number")
            j_area  = st.selectbox("Where would you like to contribute?", [
                "Curation and Speaker Relations", "Design and Media",
                "Marketing and Outreach", "Operations and Logistics", "Volunteering"])
            j_skills= st.text_area("Your relevant skills and experience")
            j_about = st.text_area("A few lines about yourself and why you want to join *")
            submitted = st.form_submit_button("Send Interest →", use_container_width=True)
            if submitted:
                errs = collect_errors(required(j_name,"Name"), email(j_email), required(j_about,"Introduction"))
                if errs:
                    for e in errs:
                        st.error(e)
                else:
                    ok = save_submission("join",{
                        "name":j_name,"email":j_email,"phone":j_phone,
                        "area":j_area,"skills":j_skills,"intro":j_about,
                    })
                    _report(ok, "Thanks for your interest! We will reach out for future editions.", site)

    # ── Collaborate ───────────────────────────────────────────────
    with tabs[2]:
        section_header("", "Collaborate With Us", "Subject to TEDx rules and guidelines.")
        with st.form("form_collab", clear_on_submit=True):
            c_org  = st.text_input("Organisation or institution *")
            c_per  = st.text_input("Your name *")
            c_mail = st.text_input("Email *")
            c_type = st.selectbox("Collaboration type", [
                "Knowledge Partner", "Media Partner", "Community Partner",
                "Venue Support", "Other"])
            c_msg  = st.text_area("How would you like to collaborate? *")
            submitted = st.form_submit_button("Send Proposal →", use_container_width=True)
            if submitted:
                errs = collect_errors(
                    required(c_org,"Organisation"), required(c_per,"Your name"),
                    email(c_mail), required(c_msg,"Message"),
                )
                if errs:
                    for e in errs:
                        st.error(e)
                else:
                    ok = save_submission("collab",{
                        "org":c_org,"person":c_per,"email":c_mail,"type":c_type,"message":c_msg,
                    })
                    _report(ok, "Proposal recorded. We will be in touch.", site)

    # ── General Enquiry ───────────────────────────────────────────
    with tabs[3]:
        section_header("", "General Enquiries", "")
        left, right = st.columns([1, 1])
        with left:
            st.markdown(f"**Email:** {site.get('email','')}")
            for s in site.get("socials", []):
                st.markdown(f"[{s['label']}]({s['url']})")
        with right:
            with st.form("form_enquiry", clear_on_submit=True):
                e_name = st.text_input("Your name *")
                e_mail = st.text_input("Email *")
                e_msg  = st.text_area("Message *")
                submitted = st.form_submit_button("Send →", use_container_width=True)
                if submitted:
                    errs = collect_errors(required(e_name,"Name"), email(e_mail), required(e_msg,"Message"))
                    if errs:
                        for e in errs:
                            st.error(e)
                    else:
                        ok = save_submission("enquiry",{"name":e_name,"email":e_mail,"message":e_msg})
                        _report(ok, "Message received. We usually reply within a few days.", site)

    divider()
    section_header("", "Event Location")
    campus_card(data.get("institution", {}))
    st.markdown("<br>", unsafe_allow_html=True)
    inst = data.get("institution", {})
    map_embed(inst.get("full_name","ICAR-NAARM") + " Hyderabad")

    render_footer(data)
