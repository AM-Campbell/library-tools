# library-tools — Development Guidelines

CLI tools (`lbm`) for managing a flat, filesystem-based personal library. See SPEC.md for the format specification.

## Project Structure

```
library-tools/
├── lbm                  # main CLI entry point (Python, executable)
├── lib/                 # Python modules
│   ├── bib.py           # library.bib generation
│   └── enrich.py        # metadata enrichment from APIs
├── SPEC.md              # format specification (authoritative)
├── GUIDE.md             # user quick reference
└── README.md            # install & usage
```

## Conventions

- **Python 3.10+**, standard library only — no pip dependencies
- `lbm` is the CLI entry point, uses subcommands: `lbm bib`, `lbm enrich`
- All commands assume the working directory is a library root (contains `books/` and `papers/`)
- TOML parsing uses `tomllib` (Python 3.11+ built-in)
- Keep it simple — this is a personal tool, not a framework
- No classes where functions will do
- Fail loudly with clear error messages

## Key Files

- **SPEC.md**: The authoritative format spec. All behavior follows from this document.
- **GUIDE.md**: Quick reference for end users.
- **lbm**: Executable Python script. Shebang line, no setup.py needed.

## Testing

Run against a library directory with real data. No test framework needed at this stage.
