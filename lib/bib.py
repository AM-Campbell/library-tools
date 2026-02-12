"""Generate library.bib from all meta.toml files."""

import tomllib
from pathlib import Path


def infer_entry_type(category: str, meta: dict) -> str:
    """Infer BibLaTeX entry type from location and fields."""
    if category == "books":
        return "book"
    if "journal" in meta:
        return "article"
    if "booktitle" in meta:
        return "inproceedings"
    return "misc"


def format_authors(names: list[str]) -> str:
    """Convert ["Surname, Given", ...] to BibLaTeX author format."""
    return " and ".join(names)


def escape_bib(value: str) -> str:
    """Escape special BibLaTeX characters."""
    # Braces and backslashes need escaping; we wrap values in braces
    # so mostly we just need to handle existing braces
    return value.replace("{", r"\{").replace("}", r"\}")


def meta_to_bib_entry(citekey: str, category: str, meta: dict) -> str:
    """Convert a single meta.toml dict to a BibLaTeX entry string."""
    entry_type = infer_entry_type(category, meta)
    lines = [f"@{entry_type}{{{citekey},"]

    # Field mapping: meta.toml key -> bib field name
    # Order matters for readability
    field_map = [
        ("title", "title", lambda v: f"{{{escape_bib(v)}}}"),
        ("authors", "author", lambda v: f"{{{format_authors(v)}}}"),
        ("editor", "editor", lambda v: f"{{{format_authors(v)}}}"),
        ("translator", "translator", lambda v: f"{{{format_authors(v)}}}"),
        ("year", "year", lambda v: f"{{{v}}}"),
        ("publisher", "publisher", lambda v: f"{{{escape_bib(v)}}}"),
        ("journal", "journaltitle", lambda v: f"{{{escape_bib(v)}}}"),
        ("booktitle", "booktitle", lambda v: f"{{{escape_bib(v)}}}"),
        ("volume", "volume", lambda v: f"{{{v}}}"),
        ("number", "number", lambda v: f"{{{v}}}"),
        ("edition", "edition", lambda v: f"{{{v}}}"),
        ("pages", "pages", lambda v: f"{{{v}}}"),
        ("doi", "doi", lambda v: f"{{{v}}}"),
        ("isbn", "isbn", lambda v: f"{{{v}}}"),
        ("url", "url", lambda v: f"{{{v}}}"),
        ("abstract", "abstract", lambda v: f"{{{escape_bib(v)}}}"),
        ("language", "language", lambda v: f"{{{', '.join(v)}}}"),
    ]

    for toml_key, bib_key, fmt in field_map:
        if toml_key in meta:
            value = meta[toml_key]
            lines.append(f"  {bib_key} = {fmt(value)},")

    lines.append("}")
    return "\n".join(lines)


def collect_entries(library_root: Path) -> list[str]:
    """Walk books/ and papers/, parse meta.toml, return bib entries."""
    entries = []

    for category in ("books", "papers"):
        category_dir = library_root / category
        if not category_dir.is_dir():
            continue

        for item_dir in sorted(category_dir.iterdir()):
            if not item_dir.is_dir():
                continue
            meta_path = item_dir / "meta.toml"
            if not meta_path.exists():
                print(f"  skip: {item_dir.name}/ (no meta.toml)")
                continue

            with open(meta_path, "rb") as f:
                meta = tomllib.load(f)

            citekey = item_dir.name
            entries.append(meta_to_bib_entry(citekey, category, meta))

    return entries


def generate(library_root: Path) -> str:
    """Generate the full library.bib content."""
    entries = collect_entries(library_root)
    return "\n\n".join(entries) + "\n" if entries else ""


def run(library_root: Path):
    """Generate library.bib and write it."""
    bib_path = library_root / "library.bib"
    content = generate(library_root)
    bib_path.write_text(content)

    # Count entries
    count = content.count("@") if content else 0
    print(f"wrote {bib_path} ({count} entries)")
