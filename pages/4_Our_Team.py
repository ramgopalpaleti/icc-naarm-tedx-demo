"""Our Team page: the people behind the platform."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st

from tedx_common import boot, hero, section_title, person_card, footer, load_data

boot("Our Team")
data = load_data()

hero("OUR TEAM", "The People Behind the Platform", "The organising team that brings each edition together.")

for group in data["team"]:
    section_title(group["group"])
    cols = st.columns(4)
    for col, member in zip(cols, group["members"]):
        with col:
            person_card(member["name"], member["role"], member["intro"], member.get("image", ""))

footer(data)
