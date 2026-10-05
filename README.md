# anonymiser

Script Python simple pour anonymiser des fichiers texte à partir d'une liste de termes à remplacer.

- Aucune dépendance externe (bibliothèque standard uniquement)
- Traite un fichier, plusieurs fichiers ou des répertoires entiers (récursif)
- Remplacement dans une copie ou directement dans les fichiers originaux
- Remplace aussi les termes situés à l'intérieur d'un mot (désactivable)

## Prérequis

Python 3.8 ou supérieur.

```bash
python3 --version
```

## Installation

### Linux / macOS

Placez `anonymiser.py` dans un dossier de votre choix, puis installez-le comme commande `anonymiser` :

```bash
# Rendre le script exécutable
chmod +x anonymiser.py

# L'installer dans ~/.local/bin (créé s'il n'existe pas)
mkdir -p ~/.local/bin
cp anonymiser.py ~/.local/bin/anonymiser
```

Vérifiez que `~/.local/bin` est dans votre `PATH` :

```bash
echo "$PATH" | tr ':' '\n' | grep ".local/bin"
```

Si la commande ne renvoie rien, ajoutez-le :

```bash
# bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc && source ~/.bashrc

# zsh (macOS par défaut)
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zshrc && source ~/.zshrc
```

Test :

```bash
anonymiser --help
```

### Installation système (pour tous les utilisateurs)

```bash
sudo install -m 755 anonymiser.py /usr/local/bin/anonymiser
```

### Windows (PowerShell)

```powershell
# Créer un dossier pour vos outils et y copier le script
New-Item -ItemType Directory -Force "$HOME\bin" | Out-Null
Copy-Item .\anonymiser.py "$HOME\bin\anonymiser.py"

# Ajouter ce dossier au PATH de l'utilisateur (nécessite de rouvrir le terminal)
[Environment]::SetEnvironmentVariable(
  "Path",
  [Environment]::GetEnvironmentVariable("Path", "User") + ";$HOME\bin",
  "User"
)
```

Utilisation après réouverture du terminal :

```powershell
py "$HOME\bin\anonymiser.py" --help
```

### Sans installation

Le script peut aussi être lancé directement depuis son dossier :

```bash
python3 anonymiser.py --help
```

### Désinstallation

```bash
rm ~/.local/bin/anonymiser          # Linux / macOS (installation utilisateur)
sudo rm /usr/local/bin/anonymiser   # installation système
```

## Utilisation

```
anonymiser [options] termes chemins [chemins ...]
```

- `termes` : fichier contenant la liste des termes à remplacer
- `chemins` : fichiers et/ou répertoires à anonymiser

### Format du fichier de termes

Un terme par ligne. Les lignes vides et celles commençant par `#` sont ignorées.

```
# termes.txt
Jean Dupont
Marie Martin;[CLIENTE]
Marseille;[VILLE]
```

| Ligne                  | Résultat                                  |
|------------------------|-------------------------------------------|
| `Jean Dupont`          | remplacé par un jeton automatique `[TERME_1]`, `[TERME_2]`… |
| `Marie Martin;[CLIENTE]` | remplacé par le texte indiqué après le `;` |

### Exemples

```bash
# Un fichier : crée document.anon.txt, l'original reste intact
anonymiser termes.txt document.txt

# Un répertoire entier, récursivement : crée un .anon à côté de chaque fichier
anonymiser termes.txt mon_dossier

# Écraser les originaux en gardant une sauvegarde .bak
anonymiser termes.txt mon_dossier --remplacer --sauvegarde

# Limiter à certaines extensions
anonymiser termes.txt mon_dossier --extensions .txt,.md,.csv

# Respecter la casse et ne remplacer que les mots entiers
anonymiser termes.txt document.txt --sensible-casse --mots-entiers
```

### Options

| Option              | Description                                                                 |
|---------------------|-----------------------------------------------------------------------------|
| `--remplacer`       | Écrase le fichier original au lieu de créer une copie `.anon`               |
| `--sauvegarde`      | Avec `--remplacer` : conserve l'original sous `nom.ext.bak`                 |
| `--extensions`      | Limite le traitement aux extensions indiquées (ex. `.txt,.md`)              |
| `--sensible-casse`  | Respecte la casse (par défaut, `dupont` et `DUPONT` sont aussi remplacés)   |
| `--mots-entiers`    | Ne remplace que les mots entiers (par défaut, les sous-chaînes aussi)       |

## Comportement

- Les termes les plus longs sont traités en premier : « Jean Dupont » est remplacé avant « Dupont ».
- Par défaut, un terme est remplacé même s'il est contenu dans un mot (`Dupont` → `[TERME_1]` dans « Dupontel »). Utilisez `--mots-entiers` pour l'éviter.
- Sont ignorés : le fichier de termes, les fichiers `.bak`, les fichiers `.anon.*` d'une exécution précédente et les fichiers qui ne sont pas du texte UTF-8.
- Les fichiers doivent être encodés en UTF-8.

## Précautions

- `--remplacer` sans `--sauvegarde` est **irréversible**. Testez d'abord sur une copie.
- Les termes courts (ex. « Art », « Lea ») provoquent des faux positifs en mode sous-chaîne (« article », « plea »). Préférez des termes plus longs ou `--mots-entiers`.
- Seuls les termes listés sont remplacés : variantes, fautes de frappe, emails, numéros de téléphone ou IBAN ne sont pas détectés automatiquement.
- Ne laissez pas les fichiers `.bak` dans un dossier que vous comptez partager : ils contiennent les données d'origine.
- Un fichier de termes copié ailleurs dans l'arborescence sera lui aussi anonymisé. Seul celui passé en argument est exclu.