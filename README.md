# Prédiction de résiliation client

Projet fil rouge EILCO, parcours IA. Le TP 1 trace les données et les expériences. Le TP 2 sert le pipeline retenu et surveille ses entrées.

- [TP 1 • Reproductibilité et choix du modèle](README_TP1.md)
- [TP 2 • API, Docker, dérive et intégration continue](README_TP2.md)

## Environnement

Dans le terminal de VS Code, depuis le dossier parent du projet pour un nouveau clone uniquement, exécuter `git clone https://github.com/NisAida1/MLOps-TP.git mlops-churn-project` puis `cd mlops-churn-project`. Pour une copie déjà disponible, ouvrir directement sa racine. Utiliser Python 3.9 pour reproduire la CI.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m pip check
```

Sous Linux ou macOS, créer l’environnement avec `python3 -m venv .venv` puis l’activer avec `source .venv/bin/activate`. Réactiver à chaque terminal. Après déplacement, recréer l’environnement et refaire les runs dans un registre neuf pour éviter les chemins absolus obsolètes.

## Retrouver les données

Le stockage DVC local est un dossier frère du dépôt. Sur une autre machine, copier ce dossier ou le reconstruire avec le générateur déterministe. Dans un clone propre, avec le stockage déjà disponible, exécuter `dvc pull`. Pour régénérer les deux objets en son absence, utiliser les commandes suivantes depuis main, sans modifications locales.

```sh
git checkout data-v1
python src/generate_data.py v1
dvc commit data/raw/churn.csv.dvc
dvc push
git checkout main
python src/generate_data.py v2
dvc commit data/raw/churn.csv.dvc
dvc push
dvc status
```

Vérifier que le pointeur reste inchangé avec `git diff --exit-code data/raw/churn.csv.dvc`. Le modèle exporté est directement utilisable par l’API sans reconstituer les expériences.

## Historique initial du TP 1

Ces commandes documentent la création du dépôt. Les tags existent déjà dans le clone. Le chemin relatif du stockage permet de transporter dépôt et stockage ensemble. Sur Unix, le chemin absolu proposé en séance est `/tmp/dvc-remote-storage`.

```sh
mkdir -p mlops-churn-project/{data/raw,data/processed,src,models}
cd mlops-churn-project
git init -b main
dvc init
mkdir -p ../dvc-remote-storage
dvc remote add -d local_remote ../dvc-remote-storage
git add .dvc .dvcignore requirements.txt .gitignore
git commit -m "chore: init git and dvc structure"
python src/generate_data.py v1
dvc add data/raw/churn.csv
git add data/raw/churn.csv.dvc data/raw/.gitignore src/generate_data.py
git commit -m "data: add churn dataset v1 (1000 rows)"
git tag -a data-v1 -m "Version 1 des donnees"
dvc push
python src/generate_data.py v2
dvc add data/raw/churn.csv
git add data/raw/churn.csv.dvc
git commit -m "data: update churn dataset to v2 (1500 rows)"
git tag -a data-v2 -m "Version 2 des donnees"
dvc push
```

Le projet suppose une identité Git configurée. Dans un dépôt neuf, renseigner au besoin `git config user.name "Prénom Nom"` et `git config user.email "adresse universitaire"` avec ses propres coordonnées.
