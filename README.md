# anonymiser

A simple Python script that anonymises text files using a list of terms to replace.

- No external dependencies (standard library only)
- Processes a single file, several files or entire directories (recursively)
- Writes the result to a copy or directly to the original files
- Also replaces terms found inside a word (can be disabled)

## Requirements

Python 3.8 or later.

```bash
python3 --version
```

## Installation

### Linux / macOS

Put `anonymiser.py` in a folder of your choice, then install it as the `anonymiser` command:

```bash
# Make the script executable
chmod +x anonymiser.py

# Install it in ~/.local/bin (created if it does not exist)
mkdir -p ~/.local/bin
cp anonymiser.py ~/.local/bin/anonymiser
```

Check that `~/.local/bin` is in your `PATH`:

```bash
echo "$PATH" | tr ':' '\n' | grep ".local/bin"
```

If the command returns nothing, add it:

```bash
# bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc && source ~/.bashrc

# zsh (macOS default)
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc && source ~/.zshrc
```

Test:

```bash
anonymiser --help
```

### System-wide installation (for all users)

```bash
sudo install -m 755 anonymiser.py /usr/local/bin/anonymiser
```

### Windows (PowerShell)

```powershell
# Create a folder for your tools and copy the script into it
New-Item -ItemType Directory -Force "$HOME\bin" | Out-Null
Copy-Item .\anonymiser.py "$HOME\bin\anonymiser.py"

# Add this folder to the user's PATH (requires reopening the terminal)
[Environment]::SetEnvironmentVariable(
  "Path",
  [Environment]::GetEnvironmentVariable("Path", "User") + ";$HOME\bin",
  "User"
)
```

Usage after reopening the terminal:

```powershell
py "$HOME\bin\anonymiser.py" --help
```

### Without installation

The script can also be run directly from its folder:

```bash
python3 anonymiser.py --help
```

### Uninstallation

```bash
rm ~/.local/bin/anonymiser          # Linux / macOS (user installation)
sudo rm /usr/local/bin/anonymiser   # system-wide installation
```

## Usage

```
anonymiser [options] terms paths [paths ...]
```

- `terms`: file containing the list of terms to replace
- `paths`: files and/or directories to anonymise

### Terms file format

One term per line. Blank lines and lines starting with `#` are ignored.

```
# terms.txt
Jean Dupont
Marie Martin;[CLIENT]
Marseille;[CITY]
```

| Line                    | Result                                                        |
|-------------------------|---------------------------------------------------------------|
| `Jean Dupont`           | replaced with an automatic token: `[TERM_1]`, `[TERM_2]`…     |
| `Marie Martin;[CLIENT]` | replaced with the text given after the `;`                    |

### Examples

```bash
# A single file: creates document.anon.txt, the original is left untouched
anonymiser terms.txt document.txt

# An entire directory, recursively: creates an .anon copy next to each file
anonymiser terms.txt my_folder

# Overwrite the originals, keeping a .bak backup
anonymiser terms.txt my_folder --replace --backup

# Only process certain extensions
anonymiser terms.txt my_folder --extensions .txt,.md,.csv

# Match case and only replace whole words
anonymiser terms.txt document.txt --case-sensitive --whole-words

# Also replace file paths
anonymiser terms.txt document.txt --path-too
```

### Options

| Option             | Description                                                                |
|--------------------|----------------------------------------------------------------------------|
| `--replace`        | Overwrites the original file instead of creating an `.anon` copy           |
| `--backup`         | With `--replace`: keeps the original as `name.ext.bak`                     |
| `--extensions`     | Only processes the given extensions (e.g. `.txt,.md`)                      |
| `--case-sensitive` | Matches case (by default, `dupont` and `DUPONT` are also replaced)         |
| `--whole-words`    | Only replaces whole words (by default, substrings are replaced too)        |
| `--path-too`       | Also replaces detected file paths with `/foo/bar` (URLs are left unchanged) |

## Behaviour

- The longest terms are processed first: "Jean Dupont" is replaced before "Dupont".
- By default, a term is replaced even when it is part of a word (`Dupont` → `[TERM_1]` in "Dupontel"). Use `--whole-words` to avoid this.
- The following are skipped: the terms file, `.bak` files, `.anon.*` files from a previous run and files that are not UTF-8 text.
- Files must be UTF-8 encoded.

## Precautions

- `--replace` without `--backup` is **irreversible**. Test on a copy first.
- Short terms (e.g. "Art", "Lea") cause false positives in substring mode ("article", "plea"). Use longer terms or `--whole-words` instead.
- Only the listed terms are replaced: variants, typos, emails, phone numbers and IBANs are not detected automatically.
- Do not leave `.bak` files in a folder you plan to share: they contain the original data.
- A copy of the terms file elsewhere in the directory tree will be anonymised too. Only the one passed as an argument is excluded.
