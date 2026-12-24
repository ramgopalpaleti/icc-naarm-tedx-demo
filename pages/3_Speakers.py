"""Speakers page: voices behind the ideas, organised by edition."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st

from tedx_common import boot, hero, section_title, person_card, footer, load_data

boot("Speakers")
data = load_data()

hero("SPEAKERS", "Meet the Voices Behind the Ideas", "Speakers from the current edition and the archive.")

section_title(f"Edition {data['edition']['number']} | {data['edition']['theme']}")
cols = st.columns(3)
for col, spk in zip(cols, data["edition"]["speakers"]):
    with col:
        person_card(spk["name"], spk["designation"], spk["bio"], spk.get("image", ""))
        st.caption(f"Talk: {spk['topic']}")
        if spk.get("talk_url"):
            st.markdown(f"[Watch the talk]({spk['talk_url']})")

section_title("Past Edition Speakers")
st.caption("Speakers from earlier editions will be listed here, each linked to their published talk when available.")

footer(data)
