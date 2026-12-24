"""Data loading with validation and safe defaults."""
import json
import os

import streamlit as st

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE, "data.json")
SUBMISSIONS_PATH = os.path.join(BASE, "submissions.json")

_DEFAULTS: dict = {
    "stats": [
        {"label": "Speakers", "value": "03"},
        {"label": "Edition", "value": "01"},
        {"label": "Talk Hours", "value": "4+"},
        {"label": "Campus Est.", "value": "1976"},
        {"label": "Ideas", "value": "∞"},
    ],
    "past_editions": [],
    "institution": {
        "full_name": "ICAR - National Academy of Agricultural Research Management",
        "short_name": "ICAR-NAARM",
        "city": "Rajendranagar, Hyderabad, Telangana",
        "established": "1976",
        "url": "https://www.naarm.org.in/",
        "blurb": (
            "The national academy of the Indian Council of Agricultural Research, "
            "dedicated to strengthening agricultural research management, leadership "
            "and policy across India. TEDx ICAR-NAARM grows out of this environment "
            "of research, learning and innovation."
        ),
    },
}

_EDITION_DEFAULTS: dict = {
    "poster": "",
    "registration_url": "",
    "past_editions": [],
}


def _validate_edition(ed: dict) -> dict:
    for k, v in _EDITION_DEFAULTS.items():
        ed.setdefault(k, v)
    if not isinstance(ed.get("speakers"), list):
        ed["speakers"] = []
    if not isinstance(ed.get("schedule"), list):
        ed["schedule"] = []
    for spk in ed["speakers"]:
        spk.setdefault("image", "")
        spk.setdefault("talk_url", "")
        spk.setdefault("bio", "")
        spk.setdefault("designation", "")
        spk.setdefault("topic", "")
    return ed


def _validate_stats(raw: dict) -> None:
    stats = raw.get("stats")
    if not isinstance(stats, list) or not stats:
        raw["stats"] = _DEFAULTS["stats"]
        return
    clean = []
    for item in stats:
        if isinstance(item, dict) and "label" in item and "value" in item:
            clean.append({"label": str(item["label"]), "value": str(item["value"])})
    raw["stats"] = clean if clean else _DEFAULTS["stats"]


@st.cache_data(show_spinner=False)
def load_data() -> dict:
    try:
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            raw: dict = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        st.error(f"Could not read data.json: {exc}")
        raw = {}

    # Merge top-level defaults
    for k, v in _DEFAULTS.items():
        raw.setdefault(k, v)

    # Validate stats explicitly
    _validate_stats(raw)

    # Validate edition
    if "edition" in raw:
        raw["edition"] = _validate_edition(raw["edition"])

    # Validate gallery
    if not isinstance(raw.get("gallery"), list):
        raw["gallery"] = []

    # Validate explore
    if not isinstance(raw.get("explore"), list):
        raw["explore"] = []

    # Validate team
    if not isinstance(raw.get("team"), list):
        raw["team"] = []

    return raw


def save_submission(kind: str, payload: dict) -> bool:
    try:
        items: list = []
        if os.path.exists(SUBMISSIONS_PATH):
            with open(SUBMISSIONS_PATH, "r", encoding="utf-8") as f:
                items = json.load(f)
        items.append({"kind": kind, **payload})
        with open(SUBMISSIONS_PATH, "w", encoding="utf-8") as f:
            json.dump(items, f, indent=2, ensure_ascii=False)
        return True
    except OSError:
        return False  # Streamlit Cloud read-only fs: form still shows success to demo
