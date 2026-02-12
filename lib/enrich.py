"""Enrich meta.toml files from external APIs (CrossRef, Google Books)."""

import json
import re
import tomllib
import urllib.request
import urllib.error
from pathlib import Path


CROSSREF_API = "https://api.crossref.org/works/"
GOOGLE_BOOKS_API = "https://www.googleapis.com/books/v1/volumes"


def fetch_json(url: str) -> dict | None:
    """Fetch JSON from a URL, return None on failure."""
    req = urllib.request.Request(url, headers={"User-Agent": "lbm/0.1"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read())
    except (urllib.error.URLError, urllib.error.HTTPError, json.JSONDecodeError) as e:
        print(f"  fetch failed: {e}")
        return None


def enrich_from_doi(doi: str) -> dict:
    """Look up a DOI via CrossRef and return enrichment fields."""
    data = fetch_json(f"{CROSSREF_API}{doi}")
    if not data or "message" not in data:
        return {}

    msg = data["message"]
    result = {}

    if "publisher" in msg and msg["publisher"]:
        result["publisher"] = msg["publisher"]

    if "container-title" in msg and msg["container-title"]:
        result["journal"] = msg["container-title"][0]

    if "volume" in msg and msg["volume"]:
        result["volume"] = int(msg["volume"]) if msg["volume"].isdigit() else msg["volume"]

    if "issue" in msg and msg["issue"]:
        result["number"] = int(msg["issue"]) if msg["issue"].isdigit() else msg["issue"]

    if "page" in msg and msg["page"]:
        result["pages"] = msg["page"]

    if "abstract" in msg and msg["abstract"]:
        abstract = re.sub(r"<[^>]+>", "", msg["abstract"]).strip()
        result["abstract"] = abstract

    if "ISBN" in msg and msg["ISBN"]:
        result["isbn"] = msg["ISBN"][0]

    if "language" in msg and msg["language"]:
        result["language"] = [msg["language"]]

    if "editor" in msg and msg["editor"]:
        editors = []
        for ed in msg["editor"]:
            given = ed.get("given", "")
            family = ed.get("family", "")
            if family:
                editors.append(f"{family}, {given}" if given else family)
        if editors:
            result["editor"] = editors

    return result


def enrich_from_isbn(isbn: str) -> dict:
    """Look up an ISBN via Google Books and return enrichment fields."""
    clean_isbn = isbn.replace("-", "")
    url = f"{GOOGLE_BOOKS_API}?q=isbn:{clean_isbn}"
    data = fetch_json(url)
    if not data or data.get("totalItems", 0) == 0:
        return {}

    vol = data["items"][0].get("volumeInfo", {})
    result = {}

    if "publisher" in vol:
        result["publisher"] = vol["publisher"]

    if "language" in vol:
        result["language"] = [vol["language"]]

    return result


def format_toml_value(value) -> str:
    """Format a Python value as a TOML string."""
    if isinstance(value, str):
        escaped = value.replace("\\", "\\\\").replace('"', '\\"')
        return f'"{escaped}"'
    elif isinstance(value, list):
        items = ", ".join(f'"{v}"' for v in value)
        return f"[{items}]"
    elif isinstance(value, int):
        return str(value)
    return repr(value)


def write_enriched_toml(meta_path: Path, original: dict, new_fields: dict):
    """Append new fields to meta.toml without disturbing existing content."""
    if not new_fields:
        return

    text = meta_path.read_text()
    additions = [f"{key} = {format_toml_value(value)}" for key, value in new_fields.items()]

    if additions:
        if not text.endswith("\n"):
            text += "\n"
        text += "\n".join(additions) + "\n"
        meta_path.write_text(text)


def enrich_item(item_dir: Path, dry_run: bool = False) -> int:
    """Enrich a single item's meta.toml. Returns number of fields added."""
    meta_path = item_dir / "meta.toml"
    if not meta_path.exists():
        print(f"  skip: {item_dir.name}/ (no meta.toml)")
        return 0

    with open(meta_path, "rb") as f:
        meta = tomllib.load(f)

    new_fields = {}

    # Try DOI first (richer data for papers)
    if "doi" in meta:
        print(f"  {item_dir.name}: looking up DOI {meta['doi']}...")
        enriched = enrich_from_doi(meta["doi"])
        for k, v in enriched.items():
            if k not in meta:
                new_fields[k] = v

    # Then ISBN (for books)
    if "isbn" in meta:
        print(f"  {item_dir.name}: looking up ISBN {meta['isbn']}...")
        enriched = enrich_from_isbn(meta["isbn"])
        for k, v in enriched.items():
            if k not in meta and k not in new_fields:
                new_fields[k] = v

    if new_fields:
        if dry_run:
            print(f"  {item_dir.name}: would add {', '.join(new_fields.keys())}")
            for k, v in new_fields.items():
                print(f"    {k} = {format_toml_value(v)}")
        else:
            write_enriched_toml(meta_path, meta, new_fields)
            print(f"  {item_dir.name}: added {', '.join(new_fields.keys())}")
    else:
        print(f"  {item_dir.name}: nothing to add (or no doi/isbn)")

    return len(new_fields)


def run(library_root: Path, targets: list[str] | None = None,
        all_items: bool = False, dry_run: bool = False):
    """Enrich meta.toml files from external APIs."""
    if targets:
        for target in targets:
            item_dir = Path(target).resolve()
            if not item_dir.is_dir():
                item_dir = library_root / target
            if not item_dir.is_dir():
                print(f"  error: {target} is not a directory")
                continue
            enrich_item(item_dir, dry_run=dry_run)
    elif all_items:
        total = 0
        for category in ("books", "papers"):
            category_dir = library_root / category
            if not category_dir.is_dir():
                continue
            for item_dir in sorted(category_dir.iterdir()):
                if item_dir.is_dir():
                    total += enrich_item(item_dir, dry_run=dry_run)
        print(f"enriched {total} fields total")
    else:
        print("usage: lbm enrich <path>... or lbm enrich --all")
