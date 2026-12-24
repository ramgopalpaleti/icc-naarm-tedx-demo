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
import copy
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
_SCHEMA_VERSION = "v7"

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
    "about":         {},
    "disclaimer":    "This TEDx event is operated under license from TED.",
}


# ── Validators ────────────────────────────────────────────────────────────────

def _validate_stats(raw: dict) -> None:
    """Ensure raw['stats'] is a list of dicts each with str 'label' and 'value'."""
    stats = raw.get("stats")
    if not isinstance(stats, list):
        log.warning("stats key missing or not a list — using defaults")
        raw["stats"] = copy.deepcopy(_STATS_DEFAULT)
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
        raw["stats"] = copy.deepcopy(_STATS_DEFAULT)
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


def _filter_items(items: list, required: tuple[str, ...], where: str) -> list:
    """Keep only dict items that carry every required key; log the rest."""
    clean = []
    for idx, item in enumerate(items):
        if isinstance(item, dict) and all(item.get(k) for k in required):
            clean.append(item)
        else:
            log.warning("%s[%d] skipped: needs keys %s, got %r", where, idx, required, item)
    return clean


def _validate_lists(data: dict) -> None:
    """Item-level checks for lists the pages index directly."""
    site = data["site"]
    for k, v in _SITE_DEFAULT.items():
        site.setdefault(k, v)
    site["socials"] = _filter_items(site.get("socials") or [], ("label", "url"), "site.socials")
    data["explore"] = _filter_items(data["explore"], ("title", "desc", "url"), "explore")
    data["gallery"] = [g for g in data["gallery"] if isinstance(g, dict)]
    for g in data["gallery"]:
        g.setdefault("title", "Photo")
        g.setdefault("category", "Event Highlights")
        g.setdefault("image", "")
    groups = []
    for gi, group in enumerate(data["team"]):
        if not isinstance(group, dict):
            log.warning("team[%d] is not a dict — skipped", gi)
            continue
        group.setdefault("group", "Team")
        group.setdefault("description", "")
        members = group.get("members") if isinstance(group.get("members"), list) else []
        group["members"] = _filter_items(members, ("name",), f"team[{gi}].members")
        for m in group["members"]:
            m.setdefault("role", m.get("position", ""))
            m.setdefault("intro", "")
            m.setdefault("image", "")
        groups.append(group)
    data["team"] = groups
    past = []
    for pi, p in enumerate(data["past_editions"]):
        if not isinstance(p, dict):
            log.warning("past_editions[%d] is not a dict — skipped", pi)
            continue
        p.setdefault("speakers", [])
        if not isinstance(p["speakers"], list):
            p["speakers"] = []
        p["speakers"] = [_validate_speaker(s, i) for i, s in enumerate(p["speakers"]) if isinstance(s, dict)]
        past.append(p)
    data["past_editions"] = past


def _validate_top(raw: dict) -> dict:
    """Merge top-level defaults and type-check every list field."""
    for key, default in _TOP_DEFAULTS.items():
        if key not in raw:
            log.warning("data.json missing top-level key '%s' — using default", key)
            raw[key] = copy.deepcopy(default)
        elif isinstance(default, list) and not isinstance(raw[key], list):
            log.warning("data.json key '%s' is not a list (%r) — reset to default", key, type(raw[key]))
            raw[key] = copy.deepcopy(default)
        elif isinstance(default, dict) and not isinstance(raw[key], dict):
            log.warning("data.json key '%s' is not a dict — reset to default", key)
            raw[key] = copy.deepcopy(default)
    return raw


# ── Editions (content/editions.json) ──────────────────────────────────────────
EDITIONS_PATH = os.path.join(BASE, "content", "editions.json")
_EDITION_FIELDS = {
    "id": "", "number": "", "status": "upcoming", "title": "", "theme": "", "year": "",
    "date": "", "venue": "", "description": "", "registration_url": "", "registration_note": "",
    "cover": "", "speakers": [], "schedule": [], "photos": [], "videos": [],
}


@st.cache_data(show_spinner=False)
def _load_editions_raw(schema_version: str) -> list:  # noqa: ARG001
    try:
        with open(EDITIONS_PATH, "r", encoding="utf-8") as f:
            raw = json.load(f)
    except OSError:
        log.info("content/editions.json not found")
        return []
    except json.JSONDecodeError as exc:
        log.error("content/editions.json is not valid JSON: %s", exc)
        return []
    items = raw.get("editions") if isinstance(raw, dict) else raw
    return items if isinstance(items, list) else []


def _clean_edition(ed: dict, idx: int) -> dict | None:
    if not isinstance(ed, dict):
        log.warning("editions[%d] is not an object — skipped", idx)
        return None
    for k, v in _EDITION_FIELDS.items():
        if not isinstance(ed.get(k), type(v)):
            ed[k] = copy.deepcopy(v)
    ed["number"] = ed["number"] or ed["id"] or f"{idx + 1:02d}"
    ed["id"] = ed["id"] or ed["number"]
    ed["status"] = ed["status"].lower() if ed["status"].lower() in {"upcoming", "current", "past"} else "upcoming"
    ed["title"] = ed["title"] or f"TEDx ICAR-NAARM — Edition {ed['number']}"
    ed["poster"] = ed["cover"]  # older pages read `poster`
    ed["speakers"] = [_validate_speaker(s, i) for i, s in enumerate(ed["speakers"]) if isinstance(s, dict)]
    for s in ed["speakers"]:
        s.setdefault("organisation", "")
    ed["schedule"] = [r for r in ed["schedule"] if isinstance(r, dict) and r.get("item")]
    ed["photos"] = [p for p in ed["photos"] if isinstance(p, dict) and p.get("image")]
    ed["videos"] = [v for v in ed["videos"] if isinstance(v, dict) and v.get("url")]
    return ed


def load_editions() -> list[dict]:
    """All editions, validated, newest number first. Deep-copied per call."""
    raw = copy.deepcopy(_load_editions_raw(_SCHEMA_VERSION))
    clean = [c for i, item in enumerate(raw) if (c := _clean_edition(item, i))]
    ids = [e["id"] for e in clean]
    if len(ids) != len(set(ids)):
        log.warning("duplicate edition ids in editions.json: %s", ids)
    return sorted(clean, key=lambda e: e["number"], reverse=True)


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
    if not raw:
        # Tell the visitor plainly; the page still renders with default content.
        st.error(
            "Some website content could not be loaded right now. "
            "You are seeing default content. Please try again later."
        )
    # Deep copy so validation never mutates the cached object
    data = copy.deepcopy(raw)

    # Merge defaults and type-check lists/dicts
    data = _validate_top(data)

    # Stats — explicit item-level check (this was the original KeyError source)
    _validate_stats(data)

    # Editions live in content/editions.json, apart from permanent content.
    editions = load_editions()
    if editions:
        current = next((e for e in editions if e["status"] != "past"), editions[0])
        data["editions"] = editions
        data["edition"] = current
        data["past_editions"] = [e for e in editions if e["status"] == "past" and e is not current]
    elif isinstance(data.get("edition"), dict):  # older data.json layout
        data["edition"] = _validate_edition(data["edition"])
        data["editions"] = [data["edition"]]
    else:
        log.warning("no edition data found — using default")
        data["edition"] = copy.deepcopy(_EDITION_DEFAULT)
        data["editions"] = [data["edition"]]

    # Item-level checks for socials, explore, gallery, team, past editions
    _validate_lists(data)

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
