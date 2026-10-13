#!/usr/bin/env python3
"""Anonymise des fichiers texte à partir d'une liste de termes.

Format du fichier de termes (un par ligne, lignes vides et # ignorées) :
    Jean Dupont                  -> remplacé par un jeton auto : [TERME_1]
    Marseille;[VILLE]            -> remplacé par le texte indiqué après le ;

Exemples :
    python anonymiser.py termes.txt document.txt
    python anonymiser.py termes.txt dossier/*.txt --sensible-casse
    python anonymiser.py termes.txt document.txt --remplacer
    python anonymiser.py termes.txt document.txt --remplacer --sauvegarde
    python anonymiser.py termes.txt document.txt --path-too

Répertoires (parcours récursif de tous les sous-dossiers) :
    python anonymiser.py termes.txt mon_dossier --remplacer --sauvegarde
    python anonymiser.py termes.txt mon_dossier --extensions .txt,.md,.csv
Les fichiers .bak, .anon.* et le fichier de termes sont ignorés, ainsi que
les fichiers qui ne sont pas du texte UTF-8.
"""
import argparse
import re
from pathlib import Path

# Chemins Unix (>= 2 segments, pas précédés de ":" pour éviter les URL type
# http://...), chemins Windows (C:\...) et chemins commençant par ~/
REGEX_CHEMIN = re.compile(
    r"(?:[A-Za-z]:\\(?:[\w.\-]+\\)*[\w.\-]+"
    r"|(?<!:)(?:/[\w.\-]+){2,}"
    r"|~(?:/[\w.\-]+)+)"
)


def charger_termes(chemin):
    termes = {}
    n = 0
    for ligne in Path(chemin).read_text(encoding="utf-8").splitlines():
        ligne = ligne.strip()
        if not ligne or ligne.startswith("#"):
            continue
        if ";" in ligne:
            terme, remplacement = (s.strip() for s in ligne.split(";", 1))
        else:
            n += 1
            terme, remplacement = ligne, f"[TERME_{n}]"
        termes[terme] = remplacement
    return termes


def construire_regex(termes, sensible_casse, mots_entiers):
    # Les termes les plus longs d'abord, pour éviter les remplacements partiels
    tries = sorted(termes, key=len, reverse=True)
    motif = "|".join(re.escape(t) for t in tries)
    if mots_entiers:
        # (?<!\w) / (?!\w) : mot entier, compatible avec les accents
        motif = rf"(?<!\w)(?:{motif})(?!\w)"
    flags = 0 if sensible_casse else re.IGNORECASE
    return re.compile(motif, flags)


def collecter_fichiers(chemins, extensions, exclus):
    """Développe les répertoires de façon récursive et filtre les fichiers."""
    trouves = []
    for chemin in map(Path, chemins):
        candidats = sorted(chemin.rglob("*")) if chemin.is_dir() else [chemin]
        for f in candidats:
            if not f.is_file():
                continue
            if f.resolve() in exclus:
                continue
            # Ignore les sauvegardes et les sorties d'une exécution précédente
            if f.suffix == ".bak" or f.stem.endswith(".anon"):
                continue
            if extensions and f.suffix.lower() not in extensions:
                continue
            trouves.append(f)
    return trouves


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument("termes", help="fichier contenant la liste des termes")
    p.add_argument("fichiers", nargs="+",
                   help="fichiers et/ou répertoires (parcourus récursivement)")
    p.add_argument("--extensions",
                   help="limiter aux extensions données, ex. : .txt,.md,.csv")
    p.add_argument("--sensible-casse", action="store_true", help="respecter la casse")
    p.add_argument("--mots-entiers", action="store_true",
                   help="ne remplacer que les mots entiers (par défaut : sous-chaînes aussi)")
    p.add_argument("--remplacer", action="store_true",
                   help="écrase le fichier original au lieu de créer une copie .anon")
    p.add_argument("--sauvegarde", action="store_true",
                   help="avec --remplacer : conserve l'original en .bak")
    p.add_argument("--path-too", action="store_true",
                   help="remplace aussi les chemins de fichiers détectés par /foo/bar")
    args = p.parse_args()
    if args.sauvegarde and not args.remplacer:
        p.error("--sauvegarde n'a de sens qu'avec --remplacer")

    termes = charger_termes(args.termes)
    if not termes:
        raise SystemExit("Aucun terme trouvé dans le fichier de termes.")
    regex = construire_regex(termes, args.sensible_casse, args.mots_entiers)
    # Table de correspondance en minuscules pour gérer l'insensibilité à la casse
    table = termes if args.sensible_casse else {k.lower(): v for k, v in termes.items()}

    def remplacer(m):
        s = m.group(0)
        return table[s if args.sensible_casse else s.lower()]

    extensions = None
    if args.extensions:
        extensions = {e if e.startswith(".") else f".{e}"
                      for e in args.extensions.lower().replace(" ", "").split(",") if e}
    # Le fichier de termes lui-même n'est jamais traité
    exclus = {Path(args.termes).resolve()}
    fichiers = collecter_fichiers(args.fichiers, extensions, exclus)
    if not fichiers:
        raise SystemExit("Aucun fichier à traiter.")

    total = 0
    for f in fichiers:
        try:
            texte = f.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            print(f"{f} ignoré (fichier non texte ou non UTF-8)")
            continue
        resultat, nb = regex.subn(remplacer, texte)
        if args.path_too:
            resultat, nb_chemins = REGEX_CHEMIN.subn("/foo/bar", resultat)
            nb += nb_chemins
        total += nb
        if args.remplacer:
            if args.sauvegarde:
                f.with_name(f.name + ".bak").write_text(texte, encoding="utf-8")
            sortie = f
        else:
            sortie = f.with_name(f"{f.stem}.anon{f.suffix}")
        sortie.write_text(resultat, encoding="utf-8")
        print(f"{f} -> {sortie} ({nb} remplacements)")

    print(f"Terminé : {len(fichiers)} fichier(s) examiné(s), {total} remplacement(s) au total.")


if __name__ == "__main__":
    main()
