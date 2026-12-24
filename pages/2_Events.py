"""Events page: current edition plus a growing archive of past editions."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st

from tedx_common import boot, hero, section_title, poster, timeline, map_embed, footer, load_data

boot("Events")
data = load_data()
edition = data["edition"]

hero("EVENTS", edition["theme"], f"Edition {edition['number']} | {edition['date']} | {edition['venue']}")

section_title("Current Edition")
left, mid, right = st.columns([3, 3, 2])
with left:
    st.markdown(edition["description"])
    st.markdown("**Registration**")
    if edition.get("registration_url"):
        st.link_button("Register Now", edition["registration_url"])
    else:
        st.info("Registration details will be published here. Write to us to be notified.")
with mid:
    st.markdown("**Event schedule**")
    timeline(edition["schedule"])
with right:
    poster(edition.get("poster", ""), "Edition poster")
    st.markdown("**Venue**")
    st.markdown(
        f'[Open in Google Maps](https://www.google.com/maps/search/'
        + edition["venue"].replace(" ", "+") + ')'
    )
    map_embed(data["institution"]["full_name"] + " " + edition["venue"], height=240)

section_title("Past Editions", "The archive grows with every edition.")
if data["past_editions"]:
    for i, past in enumerate(data["past_editions"], start=1):
        st.markdown(
            f"Edition {past.get('number', i)} | {past.get('theme', '')} | {past.get('year', '')} — Explore"
        )
else:
    st.caption("Edition 01 is our first. Past editions will appear here after each event.")

footer(data)
