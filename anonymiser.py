#!/usr/bin/env python3
"""Anonymise text files using a list of terms.

Terms file format (one per line, blank lines and # lines are ignored):
    Jean Dupont                  -> replaced with an automatic token: [TERM_1]
    Marseille;[CITY]             -> replaced with the text given after the ;

Examples:
    python anonymiser.py terms.txt document.txt
    python anonymiser.py terms.txt folder/*.txt --case-sensitive
    python anonymiser.py terms.txt document.txt --replace
    python anonymiser.py terms.txt document.txt --replace --backup
    python anonymiser.py terms.txt document.txt --path-too

Directories (all subfolders are processed recursively):
    python anonymiser.py terms.txt my_folder --replace --backup
    python anonymiser.py terms.txt my_folder --extensions .txt,.md,.csv
.bak files, .anon.* files and the terms file are skipped, as are files that
are not UTF-8 text.
"""
import argparse
import re
from pathlib import Path

# URLs are matched first so that they are left unchanged (except file://),
# then Windows paths (C:\...), Unix paths (>= 2 segments) and ~/ paths.
# Brackets are allowed in URLs because terms are replaced first ([TERM_1]).
PATH_REGEX = re.compile(
    r"(?P<url>\b(?!(?i:file):)[A-Za-z][A-Za-z0-9+]*://[\w.\-~%@:\[\]]+(?:/[\w.\-~%@+\[\]]*)*)"
    r"|[A-Za-z]:\\(?:[\w.\-]+\\)*[\w.\-]+"
    r"|(?:/[\w.\-]+){2,}"
    r"|~(?:/[\w.\-]+)+"
)


def replace_paths(text):
    """Replace file paths with /foo/bar and return (text, replacement count)."""
    count = 0

    def substitute(m):
        nonlocal count
        if m.group("url"):
            return m.group(0)
        count += 1
        return "/foo/bar"

    return PATH_REGEX.sub(substitute, text), count


def load_terms(path):
    terms = {}
    n = 0
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if ";" in line:
            term, replacement = (s.strip() for s in line.split(";", 1))
        else:
            n += 1
            term, replacement = line, f"[TERM_{n}]"
        terms[term] = replacement
    return terms


def build_regex(terms, case_sensitive, whole_words):
    # Longest terms first, to avoid partial replacements
    ordered = sorted(terms, key=len, reverse=True)
    pattern = "|".join(re.escape(t) for t in ordered)
    if whole_words:
        # (?<!\w) / (?!\w): whole word, works with accented characters
        pattern = rf"(?<!\w)(?:{pattern})(?!\w)"
    flags = 0 if case_sensitive else re.IGNORECASE
    return re.compile(pattern, flags)


def collect_files(paths, extensions, excluded):
    """Expand directories recursively and filter the files."""
    found = []
    for path in map(Path, paths):
        candidates = sorted(path.rglob("*")) if path.is_dir() else [path]
        for f in candidates:
            if not f.is_file():
                continue
            if f.resolve() in excluded:
                continue
            # Skip backups and output from a previous run
            if f.suffix == ".bak" or f.stem.endswith(".anon"):
                continue
            if extensions and f.suffix.lower() not in extensions:
                continue
            found.append(f)
    return found


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument("terms", help="file containing the list of terms")
    p.add_argument("paths", nargs="+",
                   help="files and/or directories (processed recursively)")
    p.add_argument("--extensions",
                   help="only process the given extensions, e.g. .txt,.md,.csv")
    p.add_argument("--case-sensitive", action="store_true", help="match case")
    p.add_argument("--whole-words", action="store_true",
                   help="only replace whole words (default: substrings too)")
    p.add_argument("--replace", action="store_true",
                   help="overwrite the original file instead of creating an .anon copy")
    p.add_argument("--backup", action="store_true",
                   help="with --replace: keep the original as .bak")
    p.add_argument("--path-too", action="store_true",
                   help="also replace detected file paths with /foo/bar")
    args = p.parse_args()
    if args.backup and not args.replace:
        p.error("--backup only makes sense with --replace")

    terms = load_terms(args.terms)
    if not terms:
        raise SystemExit("No terms found in the terms file.")
    regex = build_regex(terms, args.case_sensitive, args.whole_words)
    # Lowercase lookup table to handle case-insensitive matching
    table = terms if args.case_sensitive else {k.lower(): v for k, v in terms.items()}

    def substitute(m):
        s = m.group(0)
        return table[s if args.case_sensitive else s.lower()]

    extensions = None
    if args.extensions:
        extensions = {e if e.startswith(".") else f".{e}"
                      for e in args.extensions.lower().replace(" ", "").split(",") if e}
    # The terms file itself is never processed
    excluded = {Path(args.terms).resolve()}
    files = collect_files(args.paths, extensions, excluded)
    if not files:
        raise SystemExit("No files to process.")

    total = 0
    for f in files:
        try:
            text = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            print(f"{f} skipped (not a text file or not UTF-8)")
            continue
        result, count = regex.subn(substitute, text)
        if args.path_too:
            result, path_count = replace_paths(result)
            count += path_count
        total += count
        if args.replace:
            if args.backup:
                f.with_name(f.name + ".bak").write_text(text, encoding="utf-8")
            output = f
        else:
            output = f.with_name(f"{f.stem}.anon{f.suffix}")
        output.write_text(result, encoding="utf-8")
        print(f"{f} -> {output} ({count} replacements)")

    print(f"Done: {len(files)} file(s) examined, {total} replacement(s) in total.")


if __name__ == "__main__":
    main()
