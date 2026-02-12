# Personal Library Specification

Version 0.1 — February 2026

## Overview

A flat, filesystem-based personal library for books and papers. No database, no application lock-in. Everything is plain files in a Dropbox-synced directory. Metadata is TOML, notes are Markdown.

## Location

```
~/Dropbox/library/
```

## Top-Level Structure

```
library/
├── books/
└── papers/
```

The distinction between `books/` and `papers/` is organizational only — the naming convention, metadata format, and file structure are identical in both.

## Directory Naming Convention

Each item in the library gets a single directory. The directory name serves as the item's **unique identifier** and **citekey**.

### Pattern

```
{author}-{year}-{slug}[-{N}e][-vol{N}]
```

### Components

| Component | Required | Format | Description |
|-----------|----------|--------|-------------|
| `author` | yes | lowercase surname of first author | Hyphenated if multi-word (e.g. `le-guin`, `de-toqueville`, `van-gogh`, `ibn-sina`) |
| `year` | yes | four digits | Publication year of the specific edition/printing you have |
| `slug` | yes | lowercase-kebab-case | Short descriptive title, 3–6 words |
| `edition` | no | `{N}e` | Edition number, e.g. `7e`, `10e`. Omit for first editions or when edition is identified by year |
| `volume` | no | `vol{N}` | Volume number, e.g. `vol1`, `vol2` |

### Rules

- **All lowercase, kebab-case.** No capitals, no underscores, no spaces.
- **Author** is the first author's surname only. For multi-word surnames, hyphenate: `le-guin`, `de-toqueville`, `van-gogh`, `ibn-sina`. For institutional/organizational authors, use the shortest recognizable name (e.g. `who`, `apa`, `ieee`). **Parsing rule:** everything before the first four-digit number is the author component.
- **Year** is always the publication year of the thing you physically/digitally have. If you have a 2023 revised printing of a 2020 10th edition, the year is 2023.
- **Slug** should be short but unambiguous. Prioritize terms you'd actually search for. Drop articles (a, an, the) and filler words.
- **Edition suffix** is only used when the edition has a number. If editions are distinguished solely by year (e.g. DSM-5 2013 vs DSM-5-TR 2022, annual reports, standards), the year already disambiguates — no edition suffix needed.
- **Volume suffix** always comes last.
- **Revised printings** of the same edition are distinguished by year alone: `robbins-2020-pathologic-basis-disease-10e/` vs `robbins-2023-pathologic-basis-disease-10e/`.

### Examples

```
# Books
netter-2019-atlas-human-anatomy-7e/
robbins-2020-pathologic-basis-disease-10e/
kernighan-1988-c-programming-language-2e/
guyton-2020-textbook-medical-physiology-14e-vol1/
guyton-2020-textbook-medical-physiology-14e-vol2/
dsm-2022-diagnostic-statistical-manual/
knuth-1997-art-computer-programming-3e-vol1/
le-guin-1969-left-hand-darkness/
de-toqueville-1835-democracy-america/

# Papers
vaswani-2017-attention-is-all-you-need/
smith-2024-cardiac-fibrosis-mechanisms/
jones-2023-aortic-valve-calcification/
```

## Directory Contents

```
robbins-2020-pathologic-basis-disease-10e/
├── robbins-2020-pathologic-basis-disease-10e.pdf   # source file (optional)
├── meta.toml                                        # metadata
└── notes/                                           # literature notes
    ├── overview.md
    ├── p47.sa-node-impulse.md
    ├── p47.cardiac-cycle-phases.md
    └── p523-578.concentric-vs-eccentric-hypertrophy.md
```

### Source File

- **Optional.** Entries may exist for physical books with no digital copy — `meta.toml` and `notes/` are sufficient.
- Filename matches the directory name, with appropriate extension.
- One canonical source file per directory. If you have both PDF and EPUB, pick a primary; the other can coexist but one should match the directory name.
- Acceptable formats: `.pdf`, `.epub`, `.djvu`

### meta.toml

Structured metadata for the item. All fields except `title`, `authors`, and `year` are optional — include only what's relevant.

```toml
title = "Robbins & Cotran Pathologic Basis of Disease"
authors = ["Kumar, Vinay", "Abbas, Abul", "Aster, Jon"]
year = 2020
tags = ["pathology", "medicine", "histology"]

# Common optional
language = ["en"]
translator = ["Smith, John"]

# Book-specific (optional)
edition = 10
volume = 1
isbn = "978-0323531139"
publisher = "Elsevier"
editor = ["Kumar, Vinay"]

# Paper-specific (optional)
doi = "10.1038/s41591-024-01234-5"
journal = "Nature Medicine"
volume = 31
number = 4
pages = "1234-1242"
booktitle = "Proceedings of NeurIPS 2024"
url = "https://doi.org/10.1038/s41591-024-01234-5"
abstract = """
First line of abstract here...
"""
```

Note: `volume` serves double duty — book volume (multi-volume works) in `books/`, journal volume in `papers/`. In `books/`, it must match the directory suffix if present.

#### Field Reference

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| `title` | string | yes | Full title as published |
| `authors` | array of strings | yes | `"Surname, Given"` format. Order matches publication |
| `year` | integer | yes | Must match year in directory name |
| `tags` | array of strings | no | Lowercase, for your own categorization |
| `language` | array of strings | no | Language codes, e.g. `["en"]`, `["de", "en"]`. Supports multilingual works |
| `translator` | array of strings | no | `"Surname, Given"` format, same as authors |
| `edition` | integer | no | Numeric edition. Must match directory suffix if present |
| `volume` | integer | no | Book volume (must match dir suffix) in `books/`; journal volume in `papers/` |
| `isbn` | string | no | With hyphens |
| `publisher` | string | no | |
| `editor` | array of strings | no | `"Surname, Given"` format. For edited volumes |
| `doi` | string | no | Without `https://doi.org/` prefix |
| `journal` | string | no | Full journal name |
| `number` | integer | no | Journal issue number |
| `pages` | string | no | Page range, e.g. `"1234-1242"` |
| `booktitle` | string | no | Conference or proceedings name (for conference papers) |
| `url` | string | no | Canonical URL |
| `abstract` | string | no | Multi-line with triple quotes |

### notes/

A directory of atomic literature notes — one idea per note, like index cards. Created when you have notes to take; not every item needs a `notes/` directory.

#### Filename Convention

```
p{page}[.slug].md          # single page
p{start}-{end}[.slug].md   # page range
overview.md                 # the one non-page note (see below)
```

- **Page number is required** (except `overview.md`). This anchors every note to the source.
- **Slug is optional** but recommended for scannability. Lowercase kebab-case, a few words describing the idea.
- **Multiple notes per page are expected.** Each note captures one idea. Differentiate with slugs: `p47.sa-node-impulse.md`, `p47.cardiac-cycle-phases.md`.

#### What Goes in a Note

Each note should:

1. **State one idea in your own words.** This is the core of the note — your understanding, not a copy of the source.
2. **Include the relevant quote if useful.** A blockquoted passage from the source saves you from having to look it up later. But the quote supports your note, not the other way around.
3. **Be short.** Think notecard, not essay. A few sentences of your own thinking plus an optional quote.

Use the directory name when cross-referencing other library items: `[smith-2024-cardiac-fibrosis-mechanisms]`.

#### overview.md

The one non-page-anchored note. Use it for:

- The work's core thesis or argument
- Why you read it
- Your overall assessment

Still keep it short — one notecard's worth.

#### Example

`notes/p531.concentric-vs-eccentric-hypertrophy.md`:

```markdown
Concentric hypertrophy (pressure overload) adds sarcomeres in parallel —
wall thickens, chamber stays same size. Eccentric (volume overload) adds
in series — chamber dilates. This distinction maps directly to echo findings
and explains why AS and AR look so different on imaging.

> "Pressure overload... results in concentric hypertrophy, with an increase
> in wall thickness. Volume overload... results in eccentric hypertrophy,
> with dilation of the chamber." (p.531)
```

`notes/overview.md`:

```markdown
The standard pathology reference. Strongest on mechanisms of disease —
the "why" behind pathological findings. Weaker on clinical correlation
compared to Goljan. Essential for linking histology to imaging.
```

## library.bib

A BibLaTeX-compatible `.bib` file generated from all `meta.toml` files. Lives at the library root:

```
library/
├── books/
├── papers/
└── library.bib          # generated — do not hand-edit
```

### Generation Rules

- **Citekey** is the directory name (e.g. `robbins-2020-pathologic-basis-disease-10e`)
- **Entry type** is inferred, not stored:

| Location | Condition | BibLaTeX Type |
|----------|-----------|---------------|
| `books/` | — | `@book` |
| `papers/` | `journal` present | `@article` |
| `papers/` | `booktitle` present | `@inproceedings` |
| `papers/` | neither | `@misc` |

- Fields map directly from `meta.toml` to BibLaTeX fields (`authors` → `author`, `year` → `year`, etc.)
- `tags` are not included in the `.bib` output
- The file is regenerated in full each time — never manually edited

## Tooling

Python CLI (`lbm`) for library maintenance. Operates on the current directory — `cd` into your library root first.

### lbm bib

Generates `library.bib` from all `meta.toml` files across `books/` and `papers/`.

### lbm enrich

Fills in missing `meta.toml` fields from external APIs.

- **DOI → CrossRef API** — returns full citation metadata for papers (and some books)
- **ISBN → Google Books API** — returns publisher, language, etc.

```
lbm enrich books/robbins-2020-pathologic-basis-disease-10e/
lbm enrich --all              # enrich every item with a doi or isbn
lbm enrich --dry-run --all    # preview changes without writing
```

### Deferred

- **lbm add** — create a new entry from a DOI, ISBN, or interactively.
- **lbm lint** — find incomplete metadata, missing fields, naming convention violations, orphaned files.
- **ISBN extraction from PDFs** — scan first pages for ISBN patterns.

## Design Principles

1. **The filesystem is the database.** No application owns your data.
2. **Plain text everything.** TOML, Markdown, and source files. Nothing proprietary.
3. **Naming convention is the primary key.** Directory names are citekeys, search terms, and human identifiers.
4. **Flat within categories.** No nested subdirectories within `books/` or `papers/`. Tags in metadata handle categorization.
5. **Minimal required metadata.** Three required fields: title, authors, year. Everything else is optional.
6. **Dropbox syncs it.** No special sync tooling needed.


