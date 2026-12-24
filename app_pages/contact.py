"""Contact / Get Involved: four areas, real validation, honest saving.

`?form=speaker|team|collaborate|enquiry` opens a given area (used by the
"Suggest a Speaker" / "Join Our Team" buttons elsewhere on the site).
A success message appears only after utils.forms_store confirms the write.
"""
from __future__ import annotations

import html
import logging
from urllib.parse import quote_plus

import streamlit as st

from components.footer import render_footer
from components.navbar import render_navbar
from components.ui import load_css, show
from utils import forms_store
from utils import validators as v
from utils.data_loader import load_data

log = logging.getLogger("tedx.contact")

AREAS = {
    "speaker": "Suggest a Speaker",
    "team": "Join Our Team",
    "collaborate": "Collaborate With Us",
    "enquiry": "General Enquiries",
}
INTEREST = ["Curation and Speaker Relations", "Design and Media", "Marketing and Outreach",
            "Operations and Logistics", "Volunteering", "Core Team"]
COLLAB = ["Knowledge partner", "Media partner", "Community partner", "Venue or logistics support",
          "Academic collaboration", "Other"]
PICK = "Select…"


def _e(x: object) -> str:
    return html.escape(str(x or ""), quote=True)


# ── Submission flow ──────────────────────────────────────────────────────────

def _version(form: str) -> int:
    return st.session_state.setdefault(f"{form}_v", 0)


def _k(form: str, field: str) -> str:
    return f"{form}_{field}_{_version(form)}"


def _flash(form: str) -> None:
    msg = st.session_state.pop(f"{form}_flash", None)
    if msg:
        st.success(msg)


def _handle(form: str, kind: str, payload: dict, errors: list[str], success: str, contact_email: str) -> None:
    if errors:
        st.error("Please fix the following before sending:\n\n" + "\n".join(f"- {e}" for e in errors))
        return
    fp = forms_store.fingerprint(kind, payload)
    sent = st.session_state.setdefault("sent_fingerprints", set())
    if fp in sent:
        st.info("You have already sent this exact submission. There is no need to send it again.")
        return
    result = forms_store.submit(kind, payload)
    if result.ok:
        sent.add(fp)
        st.session_state[f"{form}_v"] = _version(form) + 1  # fresh, empty fields
        st.session_state[f"{form}_flash"] = success
        st.rerun()
    fallback = (f" You can also write to {contact_email}." if contact_email else "")
    st.error(result.message + fallback)


def _notice() -> None:
    show('<div class="ct-notice"><b>Please note</b>Submitting a nomination does not guarantee selection.</div>')


def _storage_banner() -> None:
    if not forms_store.is_persistent():
        show('<div class="ct-warn"><b>Online forms are not switched on yet.</b> '
             "Your details will not be saved from this page right now. "
             "Please use the contact details under General Enquiries.</div>")


# ── Forms ────────────────────────────────────────────────────────────────────

def _speaker_form(email: str) -> None:
    f = "speaker"
    _flash(f)
    _notice()
    with st.form(f"{f}_form_{_version(f)}", clear_on_submit=False, border=False):
        c1, c2 = st.columns(2, gap="medium")
        name = c1.text_input("Speaker's full name *", key=_k(f, "name"))
        background = c2.text_input("Professional background *", key=_k(f, "bg"),
                                   placeholder="e.g. Plant pathologist, ICAR institute")
        expertise = c1.text_input("Area of expertise *", key=_k(f, "exp"))
        topic = c2.text_input("Suggested topic *", key=_k(f, "topic"))
        reason = st.text_area("Why should they speak at TEDx ICAR-NAARM? *", key=_k(f, "reason"),
                              max_chars=1500, height=130)
        st.markdown('<p class="ct-sub">Your contact information</p>', unsafe_allow_html=True)
        c3, c4, c5 = st.columns(3, gap="medium")
        nominator = c3.text_input("Your name *", key=_k(f, "you"))
        mail = c4.text_input("Your email *", key=_k(f, "mail"))
        tel = c5.text_input("Your phone", key=_k(f, "tel"))
        links = st.text_area("Supporting links", key=_k(f, "links"), height=80,
                             placeholder="Profile, articles or videos — one per line, starting with https://")
        sent = st.form_submit_button("Submit nomination", type="primary")
    if sent:
        errors = v.collect_errors(
            v.required(name, "Speaker's full name"), v.required(background, "Professional background"),
            v.required(expertise, "Area of expertise"), v.required(topic, "Suggested topic"),
            v.required(reason, "Reason for nomination"), v.required(nominator, "Your name"),
            v.email(mail, "Your email"), v.phone(tel, "Your phone"), v.links(links),
        )
        payload = {"speaker_name": name, "background": background, "expertise": expertise, "topic": topic,
                   "reason": reason, "nominator_name": nominator, "nominator_email": mail,
                   "nominator_phone": tel, "links": links}
        _handle(f, "speaker", payload, errors,
                "Thank you — your nomination has been received. Our curation team reviews every nomination.", email)


def _team_form(email: str) -> None:
    f = "team"
    _flash(f)
    with st.form(f"{f}_form_{_version(f)}", border=False):
        c1, c2, c3 = st.columns(3, gap="medium")
        name = c1.text_input("Full name *", key=_k(f, "name"))
        mail = c2.text_input("Email *", key=_k(f, "mail"))
        tel = c3.text_input("Phone", key=_k(f, "tel"))
        area = st.selectbox("Area of interest *", [PICK] + INTEREST, key=_k(f, "area"))
        skills = st.text_area("Skills *", key=_k(f, "skills"), height=90, max_chars=800,
                              placeholder="e.g. photography, event logistics, social media, writing")
        intro = st.text_area("Introduce yourself *", key=_k(f, "intro"), height=120, max_chars=1200,
                             placeholder="A few lines about you and why you would like to join")
        sent = st.form_submit_button("Send application", type="primary")
    if sent:
        errors = v.collect_errors(
            v.required(name, "Full name"), v.email(mail), v.phone(tel),
            v.choice(area, INTEREST, "Area of interest"), v.required(skills, "Skills"),
            v.required(intro, "Introduction"),
        )
        payload = {"name": name, "email": mail, "phone": tel, "area": area, "skills": skills, "intro": intro}
        _handle(f, "join", payload, errors, "Thank you — your application has been received. We will be in touch.", email)


def _collab_form(email: str) -> None:
    f = "collab"
    _flash(f)
    show('<p class="ct-small">Partnerships follow the TEDx rules: no sponsor talks, and the event stays non-commercial.</p>')
    with st.form(f"{f}_form_{_version(f)}", border=False):
        c1, c2 = st.columns(2, gap="medium")
        org = c1.text_input("Organisation *", key=_k(f, "org"))
        person = c2.text_input("Contact person *", key=_k(f, "person"))
        mail = c1.text_input("Email *", key=_k(f, "mail"))
        kind = c2.selectbox("Collaboration type *", [PICK] + COLLAB, key=_k(f, "type"))
        msg = st.text_area("Message *", key=_k(f, "msg"), height=140, max_chars=1500,
                           placeholder="What would you like to do together?")
        sent = st.form_submit_button("Send proposal", type="primary")
    if sent:
        errors = v.collect_errors(
            v.required(org, "Organisation"), v.required(person, "Contact person"), v.email(mail),
            v.choice(kind, COLLAB, "Collaboration type"), v.required(msg, "Message"),
        )
        payload = {"organisation": org, "contact_person": person, "email": mail, "type": kind, "message": msg}
        _handle(f, "collaborate", payload, errors, "Thank you — your proposal has been received.", email)


def _enquiry(data: dict) -> None:
    f = "enquiry"
    site, inst = data.get("site", {}), data.get("institution", {})
    email = site.get("email", "")
    socials = [s for s in site.get("socials", []) if s.get("url")]
    venue = inst.get("full_name") or "ICAR-NAARM"
    address = site.get("address") or inst.get("city", "")
    maps = f"https://www.google.com/maps/search/?api=1&query={quote_plus(venue + ', ' + address)}"

    left, right = st.columns([5, 6], gap="large")
    with left:
        mail_html = (f'<a class="ds-link" href="mailto:{_e(email)}">{_e(email)}</a>' if email
                     else '<span class="ct-muted">To be announced — please use the form for now.</span>')
        social_html = ("".join(f'<a class="ds-link" href="{_e(s["url"])}" target="_blank" rel="noopener">{_e(s["label"])}</a><br>' for s in socials)
                       if socials else '<span class="ct-muted">Official channels will be listed here once live.</span>')
        show('<div class="ct-info">'
             f'<div><span>Official email</span>{mail_html}</div>'
             f'<div><span>Event venue</span><b>{_e(venue)}</b><br>{_e(address)}</div>'
             f'<div><span>Social media</span>{social_html}</div>'
             f'<div><span>Institution</span><a class="ds-link" href="{_e(inst.get("url") or "https://www.naarm.org.in/")}" '
             'target="_blank" rel="noopener">ICAR-NAARM website ↗</a></div>'
             f'<div><span>Map</span><a class="ds-link" href="{_e(maps)}" target="_blank" rel="noopener">Open in Google Maps ↗</a></div>'
             "</div>")
    with right:
        _flash(f)
        with st.form(f"{f}_form_{_version(f)}", border=False):
            c1, c2 = st.columns(2, gap="medium")
            name = c1.text_input("Your name *", key=_k(f, "name"))
            mail = c2.text_input("Email *", key=_k(f, "mail"))
            subject = st.text_input("Subject *", key=_k(f, "subject"))
            msg = st.text_area("Message *", key=_k(f, "msg"), height=150, max_chars=1500)
            sent = st.form_submit_button("Send message", type="primary")
        if sent:
            errors = v.collect_errors(v.required(name, "Your name"), v.email(mail),
                                      v.required(subject, "Subject"), v.required(msg, "Message"))
            payload = {"name": name, "email": mail, "subject": subject, "message": msg}
            _handle(f, "enquiry", payload, errors, "Thank you — your message has been received.", email)


# ── Page ─────────────────────────────────────────────────────────────────────

def render() -> None:
    data = load_data()
    email = data.get("site", {}).get("email", "")

    load_css("inner.css")
    load_css("contact.css")
    render_navbar("Contact")

    wanted = st.query_params.get("form", "speaker")
    default = AREAS.get(wanted, AREAS["speaker"])

    with st.container(key="inner_page"):
        with st.container(key="sec_hero"):
            show('<p class="pg-eyebrow">Contact · Get involved</p>'
                 '<h1 class="pg-title">Let’s build ideas <span class="hl">together.</span></h1>'
                 '<p class="pg-lead">Nominate a speaker, join the organising team, partner with us, or simply say hello.</p>')

        with st.container(key="sec_forms"):
            area = st.segmented_control("Choose how you would like to get involved", list(AREAS.values()),
                                        default=default, key="ct_area", label_visibility="collapsed") or default
            _storage_banner()
            with st.container(key="ct_panel"):
                show(f'<p class="ds-eyebrow">{_e(area)}</p>')
                if area == AREAS["speaker"]:
                    show('<h2 class="ds-h2">Know a voice we should hear?</h2>')
                    _speaker_form(email)
                elif area == AREAS["team"]:
                    show('<h2 class="ds-h2">Help us build the next edition.</h2>')
                    _team_form(email)
                elif area == AREAS["collaborate"]:
                    show('<h2 class="ds-h2">Partner with TEDx ICAR-NAARM.</h2>')
                    _collab_form(email)
                else:
                    show('<h2 class="ds-h2">Questions? We are listening.</h2>')
                    _enquiry(data)
            show('<p class="ct-small">Fields marked * are required. We use your details only to reply to this submission.</p>')

    render_footer(data)
