"""TEDx ICAR-NAARM demo site - Home page (Streamlit entrypoint)."""
import streamlit as st

from tedx_common import boot, hero, section_title, person_card, footer, load_data

boot("Home")
data = load_data()
site = data["site"]
edition = data["edition"]

hero(
    f"Edition {edition['number']} | {edition['theme']}",
    site["name"],
    site["welcome"],
)

# Section 2: About the platform
section_title("About the Platform")
st.markdown(site["about_short"])
st.page_link("pages/1_About.py", label="Discover Our Story →")

# Section 3: Featured event
section_title("Explore Our Latest Edition")
left, right = st.columns([3, 2])
with left:
    st.markdown(f"**{edition['theme']} | Edition {edition['number']} | {edition['year']}**")
    st.markdown(f"🗓 {edition['date']} &nbsp;&nbsp; 📍 {edition['venue']}")
    st.markdown(edition["description"])
    b1, b2 = st.columns(2)
    with b1:
        st.page_link("pages/2_Events.py", label="Explore Event", icon="🎟")
    with b2:
        if edition.get("registration_url"):
            st.link_button("Register Now", edition["registration_url"])
        else:
            st.link_button("Registration opens soon", "mailto:" + site["email"])
with right:
    st.markdown(
        '<div class="photo-tile">Event banner / hero photograph placeholder</div>',
        unsafe_allow_html=True,
    )

# Section 4: Meet the speakers
section_title("Meet the Speakers", "The voices behind the ideas.")
cols = st.columns(3)
for col, spk in zip(cols, edition["speakers"]):
    with col:
        person_card(spk["name"], spk["designation"], spk["topic"], spk.get("image", ""))
st.page_link("pages/3_Speakers.py", label="Meet All Speakers →")

# Section 5: Explore ideas
section_title("Explore Ideas", "The wider TED ecosystem in one place.")
cols = st.columns(4)
for col, item in zip(cols, data["explore"][:4]):
    with col:
        st.markdown(f"**{item['title']}**")
        st.caption(item["desc"])
        st.markdown(f"[Explore]({item['url']})")
st.page_link("pages/6_Explore_TED.py", label="Explore More →")

# Section 6: From our community
section_title("From Our Community", "Highlights, moments and behind the scenes.")
cols = st.columns(3)
for col, shot in zip(cols, data["gallery"][:3]):
    with col:
        st.markdown(
            f'<div class="photo-tile">{shot["title"]}<br>photo placeholder</div>',
            unsafe_allow_html=True,
        )
st.page_link("pages/5_Gallery.py", label="Explore Gallery →")

# Section 7: Get involved
section_title("Get Involved", "Suggest a speaker, join the team, or collaborate.")
c1, c2, c3 = st.columns(3)
for c, label in zip((c1, c2, c3), ("Suggest a Speaker", "Join Our Team", "Collaborate With Us")):
    with c:
        st.markdown(f"**{label}**")
        st.caption("Reach out and be part of the next edition.")
st.page_link("pages/7_Contact.py", label="Contact / Get Involved →")

footer(data)
