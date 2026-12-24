"""
Data loading, validation, and safe defaults for TEDx ICAR-NAARM.

Design decisions:
- load_data() is cached with a version key so any schema change busts the cache.
- Validation also runs outside the cache via validate_loaded() so a stale cached
  result is never returned to a caller without being checked first.
- All errors are logged to stderr (visible in Streamlit Cloud's log viewer) AND
  surfaced to the user via st.warning/st.error only where truly user-facing.
- save_submission() logs the outcome regardless of success or failure.
"""
import json
import logging
import os

import streamlit as st

# ── Logging setup ────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
log = logging.getLogger("tedx.data_loader")

# ── Paths ────────────────────────────────────────────────────────────────────
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE, "data.json")
SUBMISSIONS_PATH = os.path.join(BASE, "submissions.json")

# ── Schema version: bump this when data.json structure changes ───────────────
# Doing so busts @st.cache_data so the new schema is validated on the next run.
_SCHEMA_VERSION = "v5"

# ── Defaults: every key a page might access ──────────────────────────────────
_STATS_DEFAULT: list[dict] = [
    {"label": "Speakers",    "value": "03"},
    {"label": "Edition",     "value": "01"},
    {"label": "Talk Hours",  "value": "4+"},
    {"label": "Campus Est.", "value": "1976"},
    {"label": "Ideas",       "value": "∞"},
]

_INSTITUTION_DEFAULT: dict = {
    "full_name":   "ICAR - National Academy of Agricultural Research Management",
    "short_name":  "ICAR-NAARM",
    "city":        "Rajendranagar, Hyderabad, Telangana",
    "established": "1976",
    "url":         "https://www.naarm.org.in/",
    "blurb": (
        "The national academy of the Indian Council of Agricultural Research, "
        "dedicated to strengthening agricultural research management, leadership "
        "and policy across India. TEDx ICAR-NAARM grows out of this environment "
        "of research, learning and innovation."
    ),
}

_SITE_DEFAULT: dict = {
    "name":         "TEDx ICAR-NAARM",
    "tagline":      "Ideas worth spreading, rooted in research.",
    "welcome":      "Welcome to TEDx ICAR-NAARM.",
    "about_short":  "A platform for ideas worth spreading.",
    "email":        "",
    "maps_query":   "ICAR-NAARM Hyderabad",
    "socials":      [],
    "institution_url": "https://www.naarm.org.in/",
}

_EDITION_DEFAULT: dict = {
    "number":           "01",
    "theme":            "Ideas Worth Spreading",
    "year":             "2027",
    "date":             "To be announced",
    "venue":            "ICAR-NAARM Campus, Hyderabad",
    "description":      "",
    "poster":           "",
    "registration_url": "",
    "speakers":         [],
    "schedule":         [],
}

_TOP_DEFAULTS: dict = {
    "stats":         _STATS_DEFAULT,
    "past_editions": [],
    "institution":   _INSTITUTION_DEFAULT,
    "site":          _SITE_DEFAULT,
    "gallery":       [],
    "explore":       [],
    "team":          [],
    "about_ted":     "",
    "about_tedx":    "",
    "about_local":   "",
    "objectives":    [],
    "disclaimer":    "This TEDx event is operated under license from TED.",
}


# ── Validators ────────────────────────────────────────────────────────────────

def _validate_stats(raw: dict) -> None:
    """Ensure raw['stats'] is a list of dicts each with str 'label' and 'value'."""
    stats = raw.get("stats")
    if not isinstance(stats, list):
        log.warning("stats key missing or not a list — using defaults")
        raw["stats"] = _STATS_DEFAULT
        return
    clean: list[dict] = []
    for idx, item in enumerate(stats):
        if not isinstance(item, dict):
            log.warning("stats[%d] is not a dict (%r) — skipped", idx, item)
            continue
        label = item.get("label")
        value = item.get("value")
        if label is None or value is None:
            log.warning(
                "stats[%d] missing 'label' or 'value' (keys present: %s) — skipped",
                idx, list(item.keys()),
            )
            continue
        clean.append({"label": str(label), "value": str(value)})
    if not clean:
        log.warning("No valid stats items found — using defaults")
        raw["stats"] = _STATS_DEFAULT
    else:
        raw["stats"] = clean
        log.info("stats validated: %d items", len(clean))


def _validate_speaker(spk: dict, idx: int) -> dict:
    defaults = {"image": "", "talk_url": "", "bio": "", "designation": "", "topic": "", "name": f"Speaker {idx+1}"}
    for k, v in defaults.items():
        spk.setdefault(k, v)
    return spk


def _validate_edition(ed: dict) -> dict:
    for k, v in _EDITION_DEFAULT.items():
        ed.setdefault(k, v)
    if not isinstance(ed.get("speakers"), list):
        log.warning("edition.speakers is not a list — reset to []")
        ed["speakers"] = []
    if not isinstance(ed.get("schedule"), list):
        log.warning("edition.schedule is not a list — reset to []")
        ed["schedule"] = []
    ed["speakers"] = [_validate_speaker(s, i) for i, s in enumerate(ed["speakers"])]
    return ed


def _validate_top(raw: dict) -> dict:
    """Merge top-level defaults and type-check every list field."""
    for key, default in _TOP_DEFAULTS.items():
        if key not in raw:
            log.warning("data.json missing top-level key '%s' — using default", key)
            raw[key] = default
        elif isinstance(default, list) and not isinstance(raw[key], list):
            log.warning("data.json key '%s' is not a list (%r) — reset to default", key, type(raw[key]))
            raw[key] = default
        elif isinstance(default, dict) and not isinstance(raw[key], dict):
            log.warning("data.json key '%s' is not a dict — reset to default", key)
            raw[key] = default
    return raw


# ── Cached loader ─────────────────────────────────────────────────────────────

@st.cache_data(show_spinner=False)
def _load_raw(schema_version: str) -> dict:  # noqa: ARG001  (version busts cache)
    """Read and do first-pass validation. Result is cached per schema version."""
    try:
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            raw: dict = json.load(f)
        log.info("data.json loaded (%d bytes)", os.path.getsize(DATA_PATH))
    except OSError as exc:
        log.error("Cannot open data.json: %s", exc)
        return {}
    except json.JSONDecodeError as exc:
        log.error("data.json is not valid JSON: %s", exc)
        return {}
    return raw


def load_data() -> dict:
    """
    Public entry point.  Always returns a fully-validated dict.
    Validation runs every call so a stale cached raw dict is still safe.
    """
    raw = _load_raw(_SCHEMA_VERSION)
    # Work on a shallow copy so we don't mutate the cache
    data = dict(raw)

    # Merge defaults and type-check lists/dicts
    data = _validate_top(data)

    # Stats — explicit item-level check (this was the original KeyError source)
    _validate_stats(data)

    # Edition
    if "edition" in data and isinstance(data["edition"], dict):
        data["edition"] = _validate_edition(data["edition"])
    else:
        log.warning("data.json missing 'edition' — using default")
        data["edition"] = _EDITION_DEFAULT.copy()

    return data


# ── Form submission ───────────────────────────────────────────────────────────

def save_submission(kind: str, payload: dict) -> bool:
    """
    Append a form submission to submissions.json.
    Returns True on success, False on failure.
    Always logs the outcome regardless.
    On Streamlit Cloud the filesystem is read-only on some plans;
    we log the failure but do NOT surface a confusing error to the user
    (the submission is treated as received for demo purposes).
    """
    try:
        items: list = []
        if os.path.exists(SUBMISSIONS_PATH):
            with open(SUBMISSIONS_PATH, "r", encoding="utf-8") as f:
                items = json.load(f)
        entry = {"kind": kind, **{k: v for k, v in payload.items() if v}}  # strip empty strings
        items.append(entry)
        with open(SUBMISSIONS_PATH, "w", encoding="utf-8") as f:
            json.dump(items, f, indent=2, ensure_ascii=False)
        log.info("Submission saved: kind=%s total=%d", kind, len(items))
        return True
    except OSError as exc:
        log.warning(
            "Could not write submission (read-only filesystem on Streamlit Cloud?): %s", exc
        )
        return False
    except (json.JSONDecodeError, ValueError) as exc:
        log.error("Submission file corrupt, resetting: %s", exc)
        try:
            with open(SUBMISSIONS_PATH, "w", encoding="utf-8") as f:
                json.dump([{"kind": kind, **payload}], f, indent=2)
        except OSError:
            pass
        return False
