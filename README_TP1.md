# TP 1 • Reproduire une expérience de prédiction du churn

## 1. Séparer code, données et modèle

Git conserve le générateur, les paramètres et le pointeur DVC. Le stockage local DVC conserve les octets de chaque jeu. MLflow associe à chaque exécution une configuration, des métriques et un pipeline sérialisé. Cette séparation permet de reconstruire un essai même après l’arrivée de nouveaux clients. Elle répond au risque de dépendances instables décrit par Sculley et al. (2015, sections 3 et 6).

La fonction logistique du générateur transforme l’ancienneté, la facture, les appels et le contrat en probabilité de départ. Le tirage de Bernoulli conserve une part aléatoire. La v2 ajoute 500 clients (graine 99) aux 1 000 initiaux (42). Les quatre variables sont complètes. On observe 855 départs sur 1 500, soit 57 %.

| Tag Git | Clients | Taille en octets | MD5 du CSV dans le pointeur |
|---|---:|---:|---|
| data-v1 | 1 000 | 20 597 | 7f5fa9459a0afb44d82f5e2743a58ad1 |
| data-v2 | 1 500 | 30 850 | 35487edb3cb46254978bda1147e1420f |

Les deux `dvc push` ont chacun transféré un objet. Git restaure le pointeur, puis DVC restaure le contenu correspondant. Le retour temporel a donné **1 501 → 1 001 → 1 501** lignes avec en-tête. Pour le rejouer dans un dépôt propre contenant les deux objets en cache, utiliser Git Bash ou remplacer chaque `wc -l data/raw/churn.csv` par `(Get-Content data/raw/churn.csv).Count` dans PowerShell.

```sh
git tag
wc -l data/raw/churn.csv
git checkout data-v1
dvc checkout
wc -l data/raw/churn.csv
git checkout main
dvc checkout
wc -l data/raw/churn.csv
git status
```

## 2. Comparer les modèles à données constantes

Après [installation](README.md), fixer dans `params.yaml` le chemin de v2, la fraction de test 0,2 et la graine 42. Pour chaque ligne du tableau, modifier la section model puis exécuter `python src/train.py`. Les forêts utilisent les clés n_estimators et max_depth. Seule la régression utilise C. Le fichier livré conserve le dernier essai.

| type et réglages | Accuracy | F1 départ | ROC-AUC | Identifiant MLflow |
|---|---:|---:|---:|---|
| random_forest, 100 arbres, profondeur 6 | 0,6933 | 0,7401 | **0,7673** | f2b66b0ace1b4d11a3b870c4c134692c |
| logistic_regression, C = 0,5 | **0,7000** | **0,7443** | 0,7637 | 5fd304e04f7d4855898a3a363f669993 |
| random_forest, 250 arbres, profondeur 10 | 0,6867 | 0,7374 | 0,7472 | a77f5681cdff45b3ac12f50fec4180f1 |

Le partage stratifié maintient la proportion de départs dans les 1 200 observations d’apprentissage et les 300 de test. Le ColumnTransformer ajuste StandardScaler et OneHotEncoder uniquement sur l’apprentissage. La première modalité est omise pour éviter une redondance avec l’interception. Le pipeline applique les mêmes transformations à chaque client de l’API.

**Décision.** Je privilégie le F1, moyenne harmonique de la précision et du rappel, car le service prend une décision binaire et aucun coût relatif des erreurs n’est fourni. La régression identifie 131 départs sur 171 (rappel de 76,6 %) pour 181 alertes (précision de 72,4 %). La première forêt détecte autant de départs avec deux fausses alertes supplémentaires. Son AUC légèrement supérieure pourrait intéresser une campagne qui classe les clients avant de fixer un quota. La forêt profonde récupère un départ supplémentaire au prix de cinq fausses alertes de plus que la régression. L’augmentation de complexité ne se justifie pas ici.

![Matrice de la régression logistique, classe 1 pour un départ](preuves/matrice.png)

Les faibles écarts sur une seule partition ne démontrent pas une supériorité générale. Pour une décision industrielle, il faudrait sélectionner les réglages par validation croisée, conserver un test indépendant et chiffrer le coût des appels inutiles et des départs manqués.

## 3. Registre et vérification

Exécuter `mlflow ui --port 5001`, ouvrir [MLflow](http://127.0.0.1:5001), choisir **Telco-Churn-Prediction**, cocher les trois runs et utiliser **Compare**. Dans Artifacts du deuxième run, ouvrir confusion_matrix.png puis model/MLmodel. La signature exige deux entiers longs (ancienneté et appels), un double (facture) et une chaîne (contrat). La sortie est un vecteur int64. Trois lignes illustrent le format dans input_example.json. L’avertissement MLflow sur les entiers manquants justifie le rejet des valeurs nulles en entrée.

Dans un registre neuf, utiliser **Register model → Create New Model → churn-predictor**, puis **Models → Version 1 → Aliases → production**. L’enregistrement réalisé ici passe par l’API équivalente, avec `python src/promote.py ID_DU_RUN` en remplaçant l’identifiant par celui du run choisi. Ne réaliser la promotion qu’une fois pour conserver la version 1. L’alias permet au TP 2 de charger la version validée indépendamment du dernier entraînement. Arrêter l’interface avec Ctrl+C.

```sh
git add params.yaml src/train.py src/promote.py .gitignore README_TP1.md preuves
git commit -m "feat(tp1): add parameterized training pipeline and mlflow tracking"
git tag
git status
```

### Vérifications visuelles

Le graphique par défaut de Compare affiche l’accuracy. Le tableau de la section 2 reprend également le F1 et la ROC-AUC des trois runs.

![Comparaison des trois runs dans MLflow](preuves/comparaison.png)

![Version 1 et alias production dans MLflow](preuves/registre.png)
