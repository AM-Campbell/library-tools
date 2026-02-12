# Library Quick Reference

## Add a book or paper

```
books/{author}-{year}-{slug}[-{N}e][-vol{N}]/
```

- All lowercase, kebab-case
- Author = first author's surname (`le-guin`, `von-neumann`)
- Year = year of the edition/printing you have
- Slug = 3-6 words, drop articles
- Append `-2e`, `-7e` etc. for editions (omit for 1st)
- Append `-vol1`, `-vol2` for multi-volume

Example: `books/kernighan-1988-c-programming-language-2e/`

## What goes in the directory

```
kernighan-1988-c-programming-language-2e/
├── kernighan-1988-c-programming-language-2e.pdf   (optional)
├── meta.toml                                       (required)
└── notes/                                          (when you have notes)
```

Source file is optional — physical-only books just need `meta.toml` and `notes/`.

## meta.toml

Three required fields, everything else optional:

```toml
title = "The C Programming Language"
authors = ["Kernighan, Brian", "Ritchie, Dennis"]
year = 1988
tags = ["programming", "c"]
edition = 2
isbn = "978-0131103627"
publisher = "Prentice Hall"
```

Common optional fields:

| Field | When to use |
|-------|-------------|
| `tags` | Always encouraged — your own categorization |
| `isbn` | Books — enables auto-enrichment |
| `doi` | Papers — enables auto-enrichment |
| `publisher` | Books |
| `journal` | Journal papers |
| `number` | Journal issue number |
| `pages` | Paper page range, e.g. `"1234-1242"` |
| `booktitle` | Conference papers (proceedings name) |
| `editor` | Edited volumes — `"Surname, Given"` format |
| `language` | Non-English or multilingual works, e.g. `["de", "en"]` |
| `translator` | Translated works — `"Surname, Given"` format |
| `volume` | Multi-volume books or journal volume |
| `edition` | Numbered editions (omit for 1st) |

Tip: just add `isbn` or `doi` and run `lbm enrich` to fill in the rest.

## Taking notes

Notes live in `notes/` — one idea per file, like index cards.

### Naming

```
p36.md                              # page, no slug
p36.pointer-arithmetic.md           # page + slug
p100-115.memory-management.md       # page range + slug
overview.md                         # thesis, why you read it, assessment
```

Multiple notes per page is normal — use slugs to differentiate.

### Writing a note

1. State the idea in your own words (this is the point)
2. Include the quote as a blockquote if useful (saves looking it up)
3. Keep it short — notecard, not essay

```markdown
Pointer arithmetic in C operates in units of the pointed-to type,
not bytes. So p+1 advances by sizeof(*p). This is why array indexing
and pointer arithmetic are interchangeable — a[i] is just *(a+i).

> "If p is a pointer to some element of an array, then p++ increments
> p to point to the next element" (p.99)
```

### overview.md

The one non-page note. What's the book about, why did you read it, what's the verdict. One notecard.

## Cross-references

Link to other library items by directory name: `[vaswani-2017-attention-is-all-you-need]`

## Tooling

### lbm bib

Generates `library.bib` from all meta.toml files. Never hand-edit the .bib — regenerate it.

```
lbm bib
```

### lbm enrich

Fills in missing meta.toml fields from DOI (CrossRef) or ISBN (Google Books).

```
lbm enrich books/some-book/          # enrich one item
lbm enrich --all                     # enrich everything with a doi or isbn
lbm enrich --dry-run --all           # preview without writing
```

### library.bib entry types

Inferred automatically:
- `books/` → `@book`
- `papers/` + `journal` → `@article`
- `papers/` + `booktitle` → `@inproceedings`
- `papers/` + neither → `@misc`
