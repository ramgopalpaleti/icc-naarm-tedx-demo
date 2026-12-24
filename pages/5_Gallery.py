"""Gallery page: moments worth remembering."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st

from tedx_common import boot, hero, section_title, tile, footer, load_data

boot("Gallery")
data = load_data()

hero("GALLERY", "Moments Worth Remembering", "Photographs and videos from the TEDx ICAR-NAARM experience.")

categories = ["All"] + sorted({item["category"] for item in data["gallery"]})
choice = st.selectbox("Filter by category", categories)

shown = (
    data["gallery"]
    if choice == "All"
    else [item for item in data["gallery"] if item["category"] == choice]
)

cols = st.columns(3)
for idx, item in enumerate(shown):
    with cols[idx % 3]:
        tile(item["title"], item["category"], item.get("image", ""))

section_title("Videos")
st.caption("Event films and published talks will be embedded here as they release.")

footer(data)
