"""Adds a picture to each lead: the event's own share image (og:image) from its
official page, saved into assets/events/ so the dashboard never depends on
another site allowing hotlinks. Leads with no image get a branded tile instead.

Standard library only. Run on its own:  python scripts/images.py
"""

from __future__ import annotations

import json
import re
import urllib.request
from html import unescape
from pathlib import Path
from urllib.parse import urljoin

ROOT = Path(__file__).resolve().parent.parent
LEADS_PATH = ROOT / "data" / "leads.json"
OUT_DIR = ROOT / "assets" / "events"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15"
MAX_BYTES = 4_000_000
FORM_HOSTS = ("surveymonkey.", "forms.gle", "docs.google.com", "typeform.", "jotform.", "forms.eab.com", "formstack.", "cognitoforms.")
EXT = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp", "image/gif": ".gif"}

META_RE = re.compile(r"<meta\b[^>]*>", re.I)
ATTR_RE = re.compile(r'([a-zA-Z:_-]+)\s*=\s*("([^"]*)"|\'([^\']*)\')')


def _get(url: str, limit: int) -> tuple[bytes, str]:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read(limit + 1), r.headers.get_content_type()


def find_image(page_url: str) -> str | None:
    if not page_url.startswith(("http://", "https://")) or page_url.lower().endswith(".pdf"):
        return None
    if any(h in page_url.lower() for h in FORM_HOSTS):  # form sites show their own logo, not the event
        return None
    html, ctype = _get(page_url, 2_000_000)
    if "html" not in ctype:
        return None
    text = html.decode("utf-8", "ignore")
    for tag in META_RE.findall(text):
        attrs = {m[0].lower(): unescape(m[2] or m[3]) for m in ATTR_RE.findall(tag)}
        key = (attrs.get("property") or attrs.get("name") or "").lower()
        if key in ("og:image", "og:image:secure_url", "twitter:image") and attrs.get("content"):
            return urljoin(page_url, attrs["content"].strip())
    return None


def save_image(lead_id: str, img_url: str) -> str | None:
    if not img_url.startswith(("http://", "https://")):
        return None
    data, ctype = _get(img_url, MAX_BYTES)
    if ctype not in EXT or len(data) > MAX_BYTES or len(data) < 2_000:
        return None
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / f"{lead_id}{EXT[ctype]}"
    path.write_bytes(data)
    return str(path.relative_to(ROOT))


def add_images(store: dict) -> int:
    """Fills lead['image'] for leads that don't have one yet. Returns how many were added."""
    added = 0
    for lead in store["leads"]:
        if lead.get("image") and (ROOT / lead["image"]).exists():
            continue
        lead.setdefault("image", "")
        for page in (lead.get("info_url"), lead.get("apply_url")):
            try:
                img = find_image(page or "")
                saved = save_image(lead["id"], img) if img else None
            except Exception as exc:  # a site blocking us must not stop the run
                print(f"  image skipped for {lead['id']}: {exc}")
                saved = None
            if saved:
                lead["image"] = saved
                added += 1
                break
    return added


if __name__ == "__main__":
    store = json.loads(LEADS_PATH.read_text(encoding="utf-8"))
    n = add_images(store)
    LEADS_PATH.write_text(json.dumps(store, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Added {n} image(s).")
