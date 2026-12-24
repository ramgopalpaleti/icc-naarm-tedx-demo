"""Contact / Get Involved tests. Run from tedx_site:  python tests/test_contact.py"""
import json
import os
import sys
import tempfile
import urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import _fresh  # noqa: E402,F401  load the reload guard first, so it cannot drop our patches later

from streamlit.testing.v1 import AppTest  # noqa: E402

from utils import forms_store  # noqa: E402
from utils import validators as v  # noqa: E402

failures = []
TMP = tempfile.mkdtemp(dir=os.environ.get("KIROCREW_SCRATCH") or None)
STORE = os.path.join(TMP, "subs.json")
forms_store.LOCAL_PATH = STORE
_real_backend, _real_urlopen = forms_store.backend, forms_store.urllib.request.urlopen


def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        failures.append(msg)


def use(backend):
    forms_store.backend = lambda: backend


def saved():
    return json.load(open(STORE, encoding="utf-8")) if os.path.exists(STORE) else []


def page(form=None):
    at = AppTest.from_file(os.path.join(ROOT, "app.py"), default_timeout=60)
    at.run()
    at.switch_page("pages/7_Contact.py")
    if form:
        at.query_params["form"] = form
    at.run()
    return at


def fill(at, values):
    areas = ("_reason_", "_links_", "_skills_", "_intro_", "_msg_")
    for key, val in values.items():
        widget = at.text_area if any(a in key for a in areas) else at.text_input
        widget(key=key).input(val)


def submit(at, label):
    [b for b in at.button if b.label == label][0].click().run()


def text(at):
    return " ".join([e.value for e in at.error] + [s.value for s in at.success] + [i.value for i in at.info])


GOOD_SPEAKER = {"speaker_name_0": "Dr Test Person", "speaker_bg_0": "Plant scientist", "speaker_exp_0": "Soil health",
                "speaker_topic_0": "Living soil", "speaker_reason_0": "Clear, original research.",
                "speaker_you_0": "Nominator", "speaker_mail_0": "nominator@example.com",
                "speaker_tel_0": "+91 98765 43210", "speaker_links_0": "https://example.com/profile"}

# ── Validators ───────────────────────────────────────────────────────────────
check(v.email("a@b.co") is None and v.email("bad@") and v.email(""), "email validator")
check(v.phone("") is None and v.phone("+91 98765 43210") is None and v.phone("12ab"), "phone validator")
check(v.links("https://a.org\nhttps://b.com/x") is None and v.links("www.a.org"), "links validator")

# ── Page + layout ────────────────────────────────────────────────────────────
use("local")
at = page()
h = "".join(m.value or "" for m in at.markdown)
check(not at.exception, f"Contact renders {[str(e.value) for e in at.exception]}")
check("Submitting a nomination does not guarantee selection." in h, "nomination notice shown")
check(at.segmented_control(key="ct_area").value == "Suggest a Speaker", "opens on Suggest a Speaker")
check("Online forms are not switched on yet" not in h, "no storage warning when storage works")

# ── Speaker: required fields ─────────────────────────────────────────────────
submit(at, "Submit nomination")
t = text(at)
for msg in ["Speaker's full name is required", "Professional background is required", "Area of expertise is required",
            "Suggested topic is required", "Reason for nomination is required", "Your name is required",
            "Your email is required"]:
    check(msg in t, f"error: {msg}")
check(not at.success and saved() == [], "nothing saved, no success on invalid form")

# ── Speaker: bad formats ─────────────────────────────────────────────────────
fill(at, {**GOOD_SPEAKER, "speaker_mail_0": "not-an-email", "speaker_tel_0": "12ab", "speaker_links_0": "www.x.org"})
submit(at, "Submit nomination")
t = text(at)
check("Your email must be a valid email address" in t, "error: invalid email")
check("Your phone must be a valid phone number" in t, "error: invalid phone")
check("is not a full web address" in t, "error: invalid link")
check(saved() == [], "still nothing saved")

# ── Speaker: valid -> saved, success, fields cleared ─────────────────────────
fill(at, GOOD_SPEAKER)
submit(at, "Submit nomination")
rows = saved()
check(len(rows) == 1 and rows[0]["kind"] == "speaker" and rows[0]["data"]["speaker_name"] == "Dr Test Person",
      "valid nomination stored")
check(any("nomination has been received" in s.value for s in at.success), "success shown after real save")
check(at.text_input(key="speaker_name_1").value == "", "form cleared after success")

# ── Duplicate prevention ─────────────────────────────────────────────────────
fill(at, {k.replace("_0", "_1"): val for k, val in GOOD_SPEAKER.items()})
submit(at, "Submit nomination")
check(any("already sent this exact submission" in i.value for i in at.info) and len(saved()) == 1,
      "duplicate blocked, not saved twice")

# ── Honesty: no storage configured ───────────────────────────────────────────
use("none")
at = page()
h = "".join(m.value or "" for m in at.markdown)
check("Online forms are not switched on yet" in h, "warns up front when storage is off")
fill(at, GOOD_SPEAKER)
submit(at, "Submit nomination")
check(not at.success and any("could not be saved" in e.value for e in at.error) and len(saved()) == 1,
      "no success and no save when storage is off")

# ── Webhook backend ──────────────────────────────────────────────────────────
forms_store._config = lambda: {"backend": "webhook", "webhook_url": "https://hook.example/x"}
use("webhook")


def boom(*a, **k):
    raise urllib.error.URLError("down")


forms_store.urllib.request.urlopen = boom
at = page()
fill(at, GOOD_SPEAKER)
submit(at, "Submit nomination")
check(not at.success and any("technical problem" in e.value for e in at.error), "webhook failure -> error, no success")

posted = []


class Reply:
    status = 200
    headers = {}
    def __init__(self, text): self.text = text
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def read(self, n=-1): return self.text.encode()


def fake_reply(text):
    def fake(req, timeout=10):
        posted.append(json.loads(req.data.decode()))
        return Reply(text)
    return fake


forms_store._config = lambda: {"backend": "webhook", "webhook_url": "https://hook.example/x", "webhook_expect": "ok"}
forms_store.urllib.request.urlopen = fake_reply("forbidden")
at = page()
fill(at, GOOD_SPEAKER)
submit(at, "Submit nomination")
check(not at.success and any("technical problem" in e.value for e in at.error),
      "webhook 200 'forbidden' (wrong key) is NOT treated as saved")

posted.clear()
forms_store.urllib.request.urlopen = fake_reply("ok")
at = page()
fill(at, GOOD_SPEAKER)
submit(at, "Submit nomination")
check(at.success and posted and posted[0]["kind"] == "speaker" and posted[0]["data"]["topic"] == "Living soil",
      "webhook 'ok' -> data posted, success shown")
forms_store.urllib.request.urlopen = _real_urlopen

# ── Team / Collaborate / Enquiry ─────────────────────────────────────────────
use("local")
at = page("team")
check(at.segmented_control(key="ct_area").value == "Join Our Team", "?form=team opens Join Our Team")
submit(at, "Send application")
check("Please choose a area of interest" in text(at) or "Please choose a area of interest." in text(at)
      or "area of interest" in text(at).lower(), "team: area of interest required")
at.text_input(key="team_name_0").input("Team Applicant")
at.text_input(key="team_mail_0").input("apply@example.com")
at.selectbox(key="team_area_0").set_value("Design and Media")
at.text_area(key="team_skills_0").input("Photography")
at.text_area(key="team_intro_0").input("I love events.")
submit(at, "Send application")
check(any("application has been received" in s.value for s in at.success) and saved()[-1]["kind"] == "join",
      "team application stored")

at = page("collaborate")
submit(at, "Send proposal")
check("Organisation is required" in text(at) and "Email is required" in text(at), "collaborate: required errors")
at.text_input(key="collab_org_0").input("Test Org")
at.text_input(key="collab_person_0").input("Contact Person")
at.text_input(key="collab_mail_0").input("org@example.com")
at.selectbox(key="collab_type_0").set_value("Media partner")
at.text_area(key="collab_msg_0").input("Let us partner.")
submit(at, "Send proposal")
check(any("proposal has been received" in s.value for s in at.success) and saved()[-1]["kind"] == "collaborate",
      "collaboration stored")

at = page("enquiry")
h = "".join(m.value or "" for m in at.markdown)
for label in ["Official email", "Event venue", "Social media", "Map", "ICAR - National Academy of Agricultural Research Management"]:
    check(label in h, f"enquiries shows '{label}'")
check("https://www.google.com/maps/search/?api=1&amp;query=" in h, "Google Maps link to the venue")
check("To be announced" in h, "unverified email is not invented")
at.text_input(key="enquiry_name_0").input("Visitor")
at.text_input(key="enquiry_mail_0").input("visitor@example.com")
at.text_input(key="enquiry_subject_0").input("Dates")
at.text_area(key="enquiry_msg_0").input("When is the event?")
submit(at, "Send message")
check(any("message has been received" in s.value for s in at.success) and saved()[-1]["kind"] == "enquiry",
      "enquiry stored")

forms_store.backend = _real_backend
print(f"\n{len(failures)} failure(s)")
sys.exit(1 if failures else 0)
