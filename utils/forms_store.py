"""Where form submissions go — and an honest answer about whether they got there.

Backends (pick one in .streamlit/secrets.toml, see README "Form storage"):

  [forms]
  backend = "webhook"                 # persistent: POST JSON to your endpoint
  webhook_url = "https://script.google.com/macros/s/.../exec?key=..."
  webhook_expect = "ok"               # optional: reply text that proves the write

  [forms]
  backend = "local"                   # JSON file next to the app (local runs)

With no [forms] section:
  - on a local machine: "local"
  - on Streamlit Community Cloud: "none". Its disk is wiped on every
    restart, so we refuse to call a submission saved there.
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import logging
import os
import urllib.error
import urllib.request
from dataclasses import dataclass

import streamlit as st

log = logging.getLogger("tedx.forms")

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOCAL_PATH = os.path.join(BASE, "submissions.json")
MAX_FIELD = 2000


@dataclass
class Result:
    ok: bool
    message: str
    backend: str


def _on_streamlit_cloud() -> bool:
    return BASE.replace("\\", "/").startswith("/mount/src")


def _config() -> dict:
    try:
        cfg = st.secrets.get("forms", {})
        return dict(cfg) if cfg else {}
    except Exception:  # no secrets file at all
        return {}


def backend() -> str:
    cfg = _config()
    chosen = str(cfg.get("backend", "")).lower()
    if chosen in {"webhook", "local", "none"}:
        if chosen == "webhook" and not cfg.get("webhook_url"):
            log.error("forms.backend is 'webhook' but webhook_url is empty")
            return "none"
        return chosen
    return "none" if _on_streamlit_cloud() else "local"


def is_persistent() -> bool:
    return backend() in {"webhook", "local"}


def fingerprint(kind: str, payload: dict) -> str:
    norm = json.dumps({"k": kind, **{k: str(v).strip().lower() for k, v in sorted(payload.items())}},
                      ensure_ascii=False)
    return hashlib.sha256(norm.encode("utf-8")).hexdigest()[:16]


def _clean(payload: dict) -> dict:
    return {k: str(v).strip()[:MAX_FIELD] for k, v in payload.items() if str(v).strip()}


def _save_local(entry: dict) -> None:
    items: list = []
    if os.path.exists(LOCAL_PATH):
        with open(LOCAL_PATH, "r", encoding="utf-8") as f:
            items = json.load(f)
        if not isinstance(items, list):
            raise ValueError("submissions.json is not a list")
    items.append(entry)
    tmp = LOCAL_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(items, f, indent=2, ensure_ascii=False)
    os.replace(tmp, LOCAL_PATH)  # atomic: never leaves a half-written file


def _save_webhook(entry: dict, cfg: dict) -> None:
    body = json.dumps(entry, ensure_ascii=False).encode("utf-8")
    headers = {"Content-Type": "application/json"}
    if cfg.get("webhook_token"):
        headers["Authorization"] = f"Bearer {cfg['webhook_token']}"
    req = urllib.request.Request(cfg["webhook_url"], data=body, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=10) as r:
        if not 200 <= r.status < 300:
            raise urllib.error.HTTPError(cfg["webhook_url"], r.status, "bad status", r.headers, None)
        expect = str(cfg.get("webhook_expect", "")).strip()
        if expect:
            reply = r.read(200).decode("utf-8", "replace").strip()
            if reply != expect:  # e.g. Apps Script answers 200 "forbidden" on a wrong key
                raise ValueError(f"webhook replied {reply[:40]!r}, expected {expect!r}")


def submit(kind: str, payload: dict) -> Result:
    """Store one submission. ok=True only when the backend confirmed the write."""
    which = backend()
    entry = {
        "kind": kind,
        "submitted_at": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
        "id": fingerprint(kind, payload),
        "data": _clean(payload),
    }
    if which == "none":
        log.warning("form %s not stored: no persistent storage configured", kind)
        return Result(False, "Online submissions are not switched on yet, so this form could not be saved.", which)
    try:
        if which == "webhook":
            _save_webhook(entry, _config())
        else:
            _save_local(entry)
    except (OSError, ValueError, urllib.error.URLError) as exc:
        log.error("form %s failed on %s backend: %s", kind, which, exc)
        return Result(False, "We could not save your submission because of a technical problem. Please try again in a few minutes.", which)
    log.info("form %s stored via %s (id=%s)", kind, which, entry["id"])
    return Result(True, "Saved", which)
