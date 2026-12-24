"""Contact / Get Involved page: four participation forms plus location."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st

from tedx_common import boot, hero, section_title, footer, load_data, save_submission

boot("Contact")
data = load_data()
site = data["site"]

hero("CONTACT", "Get Involved", "Suggest a speaker, join the team, collaborate, or say hello.")

tabs = st.tabs(["Suggest a Speaker", "Join Our Team", "Collaborate With Us", "General Enquiries"])

with tabs[0]:
    with st.form("speaker_form"):
        st.caption("Submitting a nomination does not guarantee selection.")
        s_name = st.text_input("Speaker's name")
        s_bg = st.text_input("Professional background")
        s_area = st.text_input("Area of expertise")
        s_topic = st.text_input("Suggested idea or topic")
        s_reason = st.text_area("Reason for nomination")
        s_links = st.text_input("Supporting links")
        s_contact = st.text_input("Your contact information")
        if st.form_submit_button("Submit nomination", use_container_width=True):
            save_submission(
                "speaker",
                {"name": s_name, "background": s_bg, "area": s_area,
                 "topic": s_topic, "reason": s_reason, "links": s_links,
                 "contact": s_contact},
            )
            st.success("Thank you. Your nomination has been recorded for review.")

with tabs[1]:
    with st.form("join_form"):
        j_name = st.text_input("Your name")
        j_email = st.text_input("Email")
        j_interest = st.selectbox(
            "Where would you like to help?",
            ["Curation and Speaker Relations", "Design and Media",
             "Marketing and Outreach", "Operations and Logistics", "Volunteering"],
        )
        j_why = st.text_area("A few lines about you")
        if st.form_submit_button("Send interest", use_container_width=True):
            save_submission("join", {"name": j_name, "email": j_email,
                                     "interest": j_interest, "about": j_why})
            st.success("Thanks for the interest. We will reach out for future editions.")

with tabs[2]:
    with st.form("collab_form"):
        c_org = st.text_input("Organisation / institution")
        c_person = st.text_input("Contact person")
        c_email = st.text_input("Email")
        c_idea = st.text_area("What would you like to collaborate on?")
        if st.form_submit_button("Send proposal", use_container_width=True):
            save_submission("collab", {"org": c_org, "person": c_person,
                                       "email": c_email, "idea": c_idea})
            st.success("Proposal recorded. Collaborations are subject to TEDx rules.")

with tabs[3]:
    st.markdown(f"**Email:** {site['email']}")
    for s in site["socials"]:
        st.markdown(f"[{s['label']}]({s['url']})")
    with st.form("enquiry_form"):
        e_name = st.text_input("Your name")
        e_email = st.text_input("Email")
        e_msg = st.text_area("Message")
        if st.form_submit_button("Send enquiry", use_container_width=True):
            save_submission("enquiry", {"name": e_name, "email": e_email, "message": e_msg})
            st.success("Message recorded. We usually reply within a few days.")

section_title("Event Location")
st.markdown(
    f"[Open {site['maps_query']} in Google Maps]"
    f"(https://www.google.com/maps/search/{site['maps_query'].replace(' ', '+')})"
)

footer(data)
