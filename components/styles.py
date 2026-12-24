"""Premium CSS for TEDx ICAR-NAARM — injected once per page via boot()."""

RED = "#E62B1E"
DEEP_RED = "#B91F19"
BLACK = "#111111"
DARK_BG = "#171717"
WHITE = "#FFFFFF"
LIGHT_GREY = "#F5F5F5"
BODY_TEXT = "#555555"

CSS = f"""
<style>
/* ── Fonts ──────────────────────────────────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=Manrope:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

/* ── Reset & base ───────────────────────────────────────────────── */
*, *::before, *::after {{ box-sizing: border-box; }}
html, body {{ margin: 0; padding: 0; }}
html, body, [class*="css"], .stApp {{
  font-family: 'Inter', 'Plus Jakarta Sans', sans-serif;
  color: {BODY_TEXT}; background: {WHITE};
}}

/* ── Hide default Streamlit chrome ──────────────────────────────── */
#MainMenu, footer, header {{ display: none !important; }}
.stDeployButton {{ display: none !important; }}
div[data-testid="stDecoration"] {{ display: none !important; }}

/* ── Page layout ────────────────────────────────────────────────── */
.block-container {{
  max-width: 1200px !important;
  padding: 0 24px 80px 24px !important;
  margin: 0 auto !important;
}}
section[data-testid="stSidebarContent"] > div:first-child {{ padding-top: 0 !important; }}

/* ── Sidebar (Streamlit page nav) – brand it dark ───────────────── */
section[data-testid="stSidebar"] {{
  background: {DARK_BG} !important;
  border-right: 1px solid #2a2a2a !important;
  min-width: 220px !important;
  max-width: 220px !important;
}}
section[data-testid="stSidebar"] * {{ color: #cccccc !important; font-size: 14px; }}
section[data-testid="stSidebar"] a:hover {{ color: {RED} !important; }}
section[data-testid="stSidebar"] .stPageLink a {{
  border-radius: 8px; padding: 8px 12px; display: block;
  transition: background .2s;
}}
section[data-testid="stSidebar"] .stPageLink a:hover {{ background: rgba(230,43,30,.15) !important; }}

/* ── Custom top-nav bar ─────────────────────────────────────────── */
.tedx-nav {{
  position: sticky; top: 0; z-index: 999;
  background: rgba(17,17,17,.97);
  backdrop-filter: blur(14px);
  -webkit-backdrop-filter: blur(14px);
  border-bottom: 1px solid rgba(255,255,255,.08);
  display: flex; align-items: center; justify-content: space-between;
  padding: 0 32px; height: 64px;
  margin: 0 -24px 32px -24px;
}}
.tedx-nav .nav-logo {{
  font-family: 'Manrope', sans-serif; font-weight: 800; font-size: 18px;
  color: {WHITE}; letter-spacing: -.3px; display: flex; align-items: center; gap: 10px;
}}
.tedx-nav .nav-logo img {{
  width: 36px; height: 36px; border-radius: 50%;
  background: {WHITE}; padding: 2px; object-fit: contain;
}}
.tedx-nav .nav-links {{
  display: flex; gap: 4px; align-items: center; list-style: none; margin: 0; padding: 0;
}}
.tedx-nav .nav-links a {{
  color: rgba(255,255,255,.75); font-size: 14px; font-weight: 500; padding: 8px 12px;
  border-radius: 8px; text-decoration: none; transition: color .2s, background .2s;
}}
.tedx-nav .nav-links a:hover, .tedx-nav .nav-links a.active {{
  color: {WHITE}; background: rgba(255,255,255,.08);
}}
.tedx-nav .nav-cta {{
  background: {RED}; color: {WHITE} !important; padding: 9px 20px !important;
  border-radius: 999px !important; font-weight: 700 !important; font-size: 13px !important;
  letter-spacing: .3px; transition: background .2s !important;
}}
.tedx-nav .nav-cta:hover {{ background: {DEEP_RED} !important; }}

/* ── Hero ───────────────────────────────────────────────────────── */
.tedx-hero {{
  position: relative; overflow: hidden;
  background: radial-gradient(ellipse 90% 80% at 70% 0%, rgba(230,43,30,.5) 0%, transparent 60%),
              linear-gradient(160deg, {BLACK} 0%, #1a0a08 50%, {DARK_BG} 100%);
  border-radius: 24px; padding: 90px 56px; margin-bottom: 24px;
  min-height: 420px; display: flex; align-items: center;
  border: 1px solid rgba(255,255,255,.07);
}}
.tedx-hero::before {{
  content: ""; position: absolute; top: -60%; right: -15%; width: 55%; padding-bottom: 55%;
  background: radial-gradient(circle, rgba(230,43,30,.22) 0%, transparent 70%);
  pointer-events: none;
}}
.tedx-hero .hero-content {{ position: relative; z-index: 1; max-width: 680px; }}
.tedx-hero .hero-eyebrow {{
  display: inline-flex; align-items: center; gap: 8px;
  background: rgba(230,43,30,.18); border: 1px solid rgba(230,43,30,.35);
  color: #ff9a8d; font-size: 12px; font-weight: 700; letter-spacing: 2.5px;
  text-transform: uppercase; padding: 6px 16px; border-radius: 999px; margin-bottom: 24px;
}}
.tedx-hero h1 {{
  font-family: 'Manrope', sans-serif; font-size: clamp(38px,5vw,62px);
  font-weight: 800; color: {WHITE}; margin: 0 0 20px 0; line-height: 1.08;
  letter-spacing: -1.5px;
}}
.tedx-hero h1 span {{ color: {RED}; }}
.tedx-hero p {{
  font-size: 18px; color: rgba(255,255,255,.72); line-height: 1.65;
  margin: 0 0 36px 0; max-width: 580px;
}}
.tedx-hero .hero-buttons {{ display: flex; gap: 14px; flex-wrap: wrap; }}
.tedx-hero .btn-primary {{
  background: {RED}; color: {WHITE}; padding: 14px 28px; border-radius: 999px;
  font-weight: 700; font-size: 15px; text-decoration: none; transition: background .2s, transform .2s;
  display: inline-block;
}}
.tedx-hero .btn-primary:hover {{ background: {DEEP_RED}; transform: translateY(-2px); }}
.tedx-hero .btn-secondary {{
  background: rgba(255,255,255,.1); color: {WHITE}; border: 1px solid rgba(255,255,255,.2);
  padding: 14px 28px; border-radius: 999px; font-weight: 600; font-size: 15px;
  text-decoration: none; transition: background .2s;
  display: inline-block;
}}
.tedx-hero .btn-secondary:hover {{ background: rgba(255,255,255,.18); }}

/* ── Ticker ─────────────────────────────────────────────────────── */
.tedx-ticker {{
  overflow: hidden; background: {RED}; border-radius: 12px;
  margin-bottom: 24px; padding: 0;
}}
.tedx-ticker .track {{
  display: inline-block; white-space: nowrap; padding: 10px 0;
  font-family: 'Manrope', sans-serif; font-weight: 700; font-size: 12px;
  letter-spacing: 3px; text-transform: uppercase; color: {WHITE};
  animation: ticker-slide 28s linear infinite;
}}
@keyframes ticker-slide {{ from {{ transform: translateX(0); }} to {{ transform: translateX(-50%); }} }}

/* ── Stats row ──────────────────────────────────────────────────── */
.tedx-stats {{ display: flex; gap: 16px; flex-wrap: wrap; margin: 0 0 20px 0; }}
.tedx-stat {{
  flex: 1 1 160px; background: {LIGHT_GREY}; border-radius: 18px;
  padding: 20px 24px; border: 1px solid #ebebeb;
}}
.tedx-stat b {{
  display: block; font-family: 'Manrope', sans-serif; font-size: 34px;
  font-weight: 800; color: {RED}; line-height: 1;
}}
.tedx-stat span {{ color: #888; font-size: 12px; letter-spacing: 1.5px; text-transform: uppercase; }}

/* ── Section headers ────────────────────────────────────────────── */
.tedx-section-label {{
  font-size: 11px; font-weight: 700; letter-spacing: 2.5px; text-transform: uppercase;
  color: {RED}; margin-bottom: 8px;
}}
.tedx-section-title {{
  font-family: 'Manrope', sans-serif; font-size: clamp(26px,3vw,38px); font-weight: 800;
  color: {BLACK}; margin: 0 0 10px 0; line-height: 1.15; letter-spacing: -.5px;
}}
.tedx-section-sub {{ color: {BODY_TEXT}; font-size: 16px; margin-bottom: 24px; max-width: 640px; }}

/* ── Divider ────────────────────────────────────────────────────── */
.tedx-divider {{ border: none; border-top: 1px solid #ebebeb; margin: 48px 0; }}

/* ── Cards ──────────────────────────────────────────────────────── */
.tedx-card {{
  background: {WHITE}; border: 1px solid #ebebeb; border-radius: 20px;
  padding: 24px; height: 100%;
  transition: transform .25s ease, box-shadow .25s ease, border-color .25s ease;
  box-shadow: 0 2px 8px rgba(0,0,0,.04);
}}
.tedx-card:hover {{
  transform: translateY(-5px); border-color: rgba(230,43,30,.25);
  box-shadow: 0 20px 40px rgba(0,0,0,.09);
}}
.tedx-card .card-icon {{
  width: 48px; height: 48px; border-radius: 14px;
  background: rgba(230,43,30,.1); display: flex; align-items: center; justify-content: center;
  font-size: 22px; margin-bottom: 16px;
}}
.tedx-card h3 {{ font-family: 'Manrope',sans-serif; font-size: 18px; font-weight: 700; color: {BLACK}; margin: 0 0 8px 0; }}
.tedx-card p {{ color: {BODY_TEXT}; font-size: 14px; line-height: 1.6; margin: 0; }}
.tedx-card .card-link {{
  display: inline-flex; align-items: center; gap: 6px;
  color: {RED}; font-size: 13px; font-weight: 600; text-decoration: none; margin-top: 14px;
}}
.tedx-card .card-link:hover {{ color: {DEEP_RED}; }}

/* ── Speaker card ───────────────────────────────────────────────── */
.speaker-card {{
  background: {WHITE}; border: 1px solid #ebebeb; border-radius: 20px; overflow: hidden;
  transition: transform .25s ease, box-shadow .25s ease;
  box-shadow: 0 2px 8px rgba(0,0,0,.04);
}}
.speaker-card:hover {{ transform: translateY(-5px); box-shadow: 0 20px 40px rgba(0,0,0,.09); }}
.speaker-card .sp-avatar {{
  width: 100%; aspect-ratio: 1; object-fit: cover;
  background: linear-gradient(135deg, {BLACK}, {DEEP_RED});
}}
.speaker-card .sp-fallback {{
  width: 100%; aspect-ratio: 1;
  background: radial-gradient(ellipse at 30% 30%, {RED} 0%, {DEEP_RED} 40%, {BLACK} 100%);
  display: flex; align-items: center; justify-content: center;
  font-family: 'Manrope', sans-serif; font-size: 42px; font-weight: 800; color: {WHITE};
}}
.speaker-card .sp-body {{ padding: 20px; }}
.speaker-card .sp-name {{ font-family: 'Manrope',sans-serif; font-size: 17px; font-weight: 700; color: {BLACK}; margin: 0 0 4px 0; }}
.speaker-card .sp-role {{ color: {RED}; font-size: 13px; font-weight: 600; margin: 0 0 8px 0; }}
.speaker-card .sp-bio {{ color: {BODY_TEXT}; font-size: 13px; line-height: 1.55; margin: 0; }}
.speaker-card .sp-topic {{
  margin-top: 12px; font-size: 12px; font-style: italic; color: #888;
  border-top: 1px solid #f0f0f0; padding-top: 10px;
}}

/* ── Event card ─────────────────────────────────────────────────── */
.event-banner {{
  background: radial-gradient(ellipse at 80% 50%, rgba(230,43,30,.35), transparent 60%),
              linear-gradient(135deg, {BLACK} 0%, #1c0a0a 100%);
  border-radius: 20px; padding: 48px 40px; color: {WHITE};
  border: 1px solid rgba(255,255,255,.07); margin-bottom: 20px;
}}
.event-banner .ev-edition {{
  font-size: 11px; font-weight: 700; letter-spacing: 2.5px; text-transform: uppercase;
  color: #ff9a8d; margin-bottom: 12px;
}}
.event-banner h2 {{
  font-family: 'Manrope', sans-serif; font-size: clamp(28px,4vw,46px);
  font-weight: 800; color: {WHITE}; margin: 0 0 16px 0; letter-spacing: -.5px; line-height: 1.1;
}}
.event-banner .ev-meta {{
  display: flex; gap: 24px; flex-wrap: wrap; color: rgba(255,255,255,.65);
  font-size: 14px; margin-bottom: 20px;
}}
.event-banner .ev-meta span {{ display: flex; align-items: center; gap: 6px; }}
.event-banner p {{ color: rgba(255,255,255,.75); font-size: 16px; line-height: 1.65; max-width: 560px; }}

/* ── Poster frame ───────────────────────────────────────────────── */
.poster-frame {{
  border-radius: 20px; overflow: hidden; box-shadow: 0 24px 48px rgba(0,0,0,.18);
  border: 1px solid #ebebeb;
}}
.poster-frame img {{ width: 100%; display: block; }}
.poster-ph {{
  aspect-ratio: 3/4; display: flex; flex-direction: column; align-items: center;
  justify-content: center; gap: 10px;
  background: repeating-linear-gradient(45deg,{LIGHT_GREY},{LIGHT_GREY} 14px,#ebebeb 14px,#ebebeb 28px);
  color: #aaa; font-size: 13px; text-align: center; padding: 24px;
}}

/* ── Timeline ───────────────────────────────────────────────────── */
.tedx-timeline {{ list-style: none; padding: 0; margin: 0; }}
.tedx-timeline li {{
  display: flex; gap: 18px; padding: 14px 0;
  border-left: 2px solid #ebebeb; padding-left: 20px; margin-left: 8px; position: relative;
}}
.tedx-timeline li::before {{
  content: ""; position: absolute; left: -8px; top: 20px; width: 14px; height: 14px;
  border-radius: 50%; background: {RED}; box-shadow: 0 0 0 4px rgba(230,43,30,.15);
}}
.tedx-timeline .tl-time {{
  font-family: 'Manrope',sans-serif; font-weight: 700; color: {RED};
  min-width: 60px; font-size: 14px;
}}
.tedx-timeline .tl-item {{ font-size: 14px; color: {BODY_TEXT}; }}

/* ── Gallery tile ───────────────────────────────────────────────── */
.gallery-tile {{
  border-radius: 16px; overflow: hidden; position: relative;
  aspect-ratio: 4/3; background: {LIGHT_GREY}; cursor: pointer;
}}
.gallery-tile img {{ width: 100%; height: 100%; object-fit: cover; display: block; transition: transform .35s ease; }}
.gallery-tile:hover img {{ transform: scale(1.04); }}
.gallery-tile .gt-label {{
  position: absolute; left: 0; bottom: 0; right: 0;
  background: linear-gradient(to top, rgba(0,0,0,.72) 0%, transparent 100%);
  padding: 28px 14px 12px 14px; color: {WHITE}; font-size: 13px; font-weight: 500;
}}
.gallery-ph {{
  width: 100%; aspect-ratio: 4/3; display: flex; flex-direction: column;
  align-items: center; justify-content: center; gap: 6px;
  background: repeating-linear-gradient(45deg,{LIGHT_GREY},{LIGHT_GREY} 14px,#ebebeb 14px,#ebebeb 28px);
  color: #bbb; font-size: 12px; text-align: center; border-radius: 16px;
}}

/* ── Campus card ────────────────────────────────────────────────── */
.campus-card {{
  display: flex; gap: 28px; align-items: flex-start;
  background: {LIGHT_GREY}; border-radius: 20px; padding: 28px;
  border: 1px solid #ebebeb;
}}
.campus-card img {{
  width: 100px; height: 100px; border-radius: 50%;
  object-fit: contain; background: {WHITE}; padding: 6px; flex-shrink: 0;
  box-shadow: 0 4px 16px rgba(0,0,0,.1);
}}
.campus-card .cc-fallback {{
  width: 100px; height: 100px; border-radius: 50%; flex-shrink: 0;
  background: radial-gradient(ellipse at 30% 30%, {RED} 0%, {DEEP_RED} 50%, {BLACK} 100%);
  display: flex; align-items: center; justify-content: center;
  font-family: 'Manrope',sans-serif; font-size: 15px; font-weight: 800; color: {WHITE}; text-align: center; line-height: 1.2;
}}
.campus-card h3 {{ font-family:'Manrope',sans-serif; font-size:20px; font-weight:800; color:{BLACK}; margin:0 0 8px 0; }}
.campus-card p {{ color:{BODY_TEXT}; font-size:14px; line-height:1.6; margin:0 0 10px 0; }}
.campus-card .cc-meta {{ display:flex; gap:16px; flex-wrap:wrap; font-size:13px; color:#888; margin-top:4px; }}
.campus-card .cc-meta b {{ color:{BLACK}; }}

/* ── Explore cards ──────────────────────────────────────────────── */
.explore-card {{
  background:{WHITE}; border:1px solid #ebebeb; border-radius:20px; overflow:hidden;
  transition:transform .25s, box-shadow .25s;
}}
.explore-card:hover {{ transform:translateY(-4px); box-shadow:0 16px 36px rgba(0,0,0,.09); }}
.explore-card .ec-top {{
  height: 90px; display:flex; align-items:center; justify-content:center;
  background: radial-gradient(ellipse at 60% 40%, rgba(230,43,30,.2) 0%, {BLACK} 100%);
  font-size: 36px;
}}
.explore-card .ec-body {{ padding:18px; }}
.explore-card h3 {{ font-family:'Manrope',sans-serif; font-size:16px; font-weight:700; color:{BLACK}; margin:0 0 6px 0; }}
.explore-card p {{ color:{BODY_TEXT}; font-size:13px; line-height:1.55; margin:0 0 12px 0; }}
.explore-card a {{
  display:inline-flex; align-items:center; gap:5px; color:{RED}; font-size:13px; font-weight:600;
  text-decoration:none;
}}
.explore-card a:hover {{ color:{DEEP_RED}; }}

/* ── Forms ──────────────────────────────────────────────────────── */
div[data-testid="stForm"] {{
  background:{LIGHT_GREY}; border:1px solid #e8e8e8 !important;
  border-radius:20px !important; padding:28px !important;
}}
.stTextInput > label, .stTextArea > label, .stSelectbox > label {{
  font-weight: 600 !important; color: {BLACK} !important; font-size: 13px !important;
}}
div[data-testid="stFormSubmitButton"] > button {{
  background: {RED} !important; color: {WHITE} !important;
  border: none !important; border-radius: 999px !important;
  padding: 10px 28px !important; font-weight: 700 !important;
  font-size: 14px !important; transition: background .2s !important;
}}
div[data-testid="stFormSubmitButton"] > button:hover {{ background: {DEEP_RED} !important; }}

/* ── Dark band section ──────────────────────────────────────────── */
.dark-band {{
  background: {BLACK}; border-radius: 24px; padding: 56px 48px; margin: 32px 0;
  color: {WHITE};
}}
.dark-band h2 {{ font-family:'Manrope',sans-serif; font-size:32px; font-weight:800; color:{WHITE}; margin:0 0 12px 0; }}
.dark-band p {{ color: rgba(255,255,255,.65); font-size:16px; line-height:1.65; }}

/* ── Map embed ──────────────────────────────────────────────────── */
.map-embed {{ border-radius:20px; overflow:hidden; border:1px solid #ebebeb; }}
.map-embed iframe {{ width:100%; height:300px; border:0; display:block; }}

/* ── Footer ─────────────────────────────────────────────────────── */
.tedx-footer {{
  background: {BLACK}; border-radius: 24px; padding: 48px 40px 32px; margin-top: 64px; color: #aaa;
}}
.tedx-footer .footer-brand {{
  font-family:'Manrope',sans-serif; font-size:20px; font-weight:800; color:{WHITE};
  margin-bottom: 8px;
}}
.tedx-footer .footer-desc {{ font-size:13px; color:#888; max-width:280px; line-height:1.6; }}
.tedx-footer h4 {{
  font-size:11px; font-weight:700; letter-spacing:2px; text-transform:uppercase;
  color: rgba(255,255,255,.4); margin:0 0 14px 0;
}}
.tedx-footer a {{ color:#ccc; text-decoration:none; font-size:13px; display:block; margin-bottom:8px; transition:color .2s; }}
.tedx-footer a:hover {{ color:{RED}; }}
.tedx-footer hr {{ border:none; border-top:1px solid #2a2a2a; margin:28px 0; }}
.tedx-footer .footer-bottom {{ display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px; }}
.tedx-footer .footer-bottom p {{ font-size:12px; color:#666; margin:0; }}
.tedx-footer .disclaimer {{ font-size:11px; color:#555; max-width:600px; }}

/* ── Responsive ─────────────────────────────────────────────────── */
@media (max-width:768px) {{
  .block-container {{ padding: 0 12px 60px 12px !important; }}
  .tedx-nav {{ padding: 0 16px; height: 56px; }}
  .tedx-nav .nav-links {{ display: none; }}
  .tedx-hero {{ padding: 52px 24px; min-height: 320px; }}
  .tedx-hero h1 {{ font-size: 32px; }}
  .campus-card {{ flex-direction: column; }}
  .event-banner {{ padding: 32px 24px; }}
  .tedx-footer {{ padding: 36px 24px 24px; }}
  .dark-band {{ padding: 36px 24px; }}
}}
@media (max-width:425px) {{
  .tedx-hero {{ padding: 40px 16px; }}
  .tedx-hero h1 {{ font-size: 26px; }}
  .tedx-hero p {{ font-size: 15px; }}
}}
</style>
"""
