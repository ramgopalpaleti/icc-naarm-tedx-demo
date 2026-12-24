"""TEDx ICAR-NAARM demo site - Home page (Streamlit entrypoint)."""
import streamlit as st

from tedx_common import (
    boot, hero, ticker, stat_row, section_title, person_card, poster, tile,
    campus_card, footer, load_data,
)

boot("Home")
data = load_data()
site = data["site"]
edition = data["edition"]

hero(
    f"Edition {edition['number']} | {edition['theme']}",
    site["name"],
    site["welcome"],
)

ticker([edition["theme"], "Ideas Worth Spreading", "ICAR-NAARM, Hyderabad", site["name"]])

stat_row([(s["label"], s["value"]) for s in data.get("stats", [])])

# Section 2: About the platform
section_title("About the Platform")
st.markdown(site["about_short"])
st.markdown("[Discover Our Story →](/About)")

# The host campus
section_title("Rooted at ICAR-NAARM", "The academy that hosts the platform.")
campus_card(data["institution"])
st.link_button("Visit the academy website", data["institution"]["url"])

# Section 3: Featured event
section_title("Explore Our Latest Edition")
left, right = st.columns([3, 2])
with left:
    st.markdown(f"**{edition['theme']} | Edition {edition['number']} | {edition['year']}**")
    st.markdown(f"🗓 {edition['date']} &nbsp;&nbsp; 📍 {edition['venue']}")
    st.markdown(edition["description"])
    b1, b2 = st.columns(2)
    with b1:
        st.link_button("Explore Event", "/Events")
    with b2:
        if edition.get("registration_url"):
            st.link_button("Register Now", edition["registration_url"])
        else:
            st.link_button("Registration opens soon", "mailto:" + site["email"])
with right:
    poster(edition.get("poster", ""), "Edition poster")

# Section 4: Meet the speakers
section_title("Meet the Speakers", "The voices behind the ideas.")
cols = st.columns(3)
for col, spk in zip(cols, edition["speakers"]):
    with col:
        person_card(spk["name"], spk["designation"], spk["topic"], spk.get("image", ""))
st.markdown("[Meet All Speakers →](/Speakers)")

# Section 5: Explore ideas (bento row)
section_title("Explore Ideas", "The wider TED ecosystem in one place.")
cols = st.columns(4)
for col, item in zip(cols, data["explore"][:4]):
    with col:
        st.markdown(f"**{item['title']}**")
        st.caption(item["desc"])
        st.markdown(f"[Explore]({item['url']})")
st.markdown("[Explore More →](/Explore_TED)")

# Section 6: From our community
section_title("From Our Community", "Highlights, moments and behind the scenes.")
cols = st.columns(3)
for col, shot in zip(cols, data["gallery"][:3]):
    with col:
        tile(shot["title"], shot["category"], shot.get("image", ""))
st.markdown("[Explore Gallery →](/Gallery)")

# Section 7: Get involved
section_title("Get Involved", "Suggest a speaker, join the team, or collaborate.")
c1, c2, c3 = st.columns(3)
for c, label in zip((c1, c2, c3), ("Suggest a Speaker", "Join Our Team", "Collaborate With Us")):
    with c:
        st.markdown(f"**{label}**")
        st.caption("Reach out and be part of the next edition.")
st.link_button("Contact / Get Involved", "/Contact")

footer(data)
