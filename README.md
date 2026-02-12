# library-tools

Simple CLI tools for managing a flat, filesystem-based personal library. No database, no application lock-in — just plain files, TOML metadata, and Markdown notes in a directory you sync however you want.

See [SPEC.md](SPEC.md) for the full format specification and [GUIDE.md](GUIDE.md) for a quick reference.

## Install

```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/library-tools.git ~/local/library-tools

# Add to PATH (add to your shell profile)
export PATH="$HOME/local/library-tools:$PATH"
```

Dependencies: Python 3.10+. No pip packages required for `lbm bib`. The `lbm enrich` command uses only the standard library (`urllib`, `json`).

## Usage

All commands operate on the current directory. `cd` into your library root (the directory containing `books/` and `papers/`) first.

```bash
cd ~/Dropbox/library   # or wherever your library lives

lbm bib                # generate library.bib from all meta.toml files
lbm enrich books/x/    # fill missing meta.toml fields from DOI/ISBN APIs
lbm enrich --all       # enrich everything that has a doi or isbn
```

## Setting Up a Library

```bash
mkdir -p ~/Dropbox/library/{books,papers}
```

That's it. Start adding items following the naming convention in the [spec](SPEC.md).

## License

MIT
