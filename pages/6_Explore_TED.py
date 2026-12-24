"""Explore TED page: discovery hub for the wider TED ecosystem."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st

from tedx_common import boot, hero, section_title, link_card, footer, load_data

boot("Explore TED")
data = load_data()

hero("EXPLORE TED", "Go Beyond the Event", "Discover talks, lessons, podcasts and communities across the TED ecosystem.")

section_title("The TED Ecosystem")
cols = st.columns(2)
for idx, item in enumerate(data["explore"]):
    with cols[idx % 2]:
        link_card(item["title"], item["desc"], item["url"])

footer(data)
