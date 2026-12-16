# Système de recommandation de films

Application Streamlit utilisant le jeu de données **MovieLens 100k** et un système de filtrage collaboratif **item-item** basé sur la similarité cosinus.

## Fonctionnalités

- Recherche des films les plus similaires à un film sélectionné.
- Génération de recommandations personnalisées pour un utilisateur.
- Affichage du nombre d'évaluations, de films et d'utilisateurs.
- Graphique des scores de similarité.

## Prérequis

- Windows 10/11
- Python 3.10 ou une version plus récente
- Connexion Internet, uniquement si le dossier `ml-100k` n'est pas déjà présent

## Installation

Depuis PowerShell ou l'Invite de commandes, placer-vous dans le dossier du projet :

```powershell
cd C:\Users\HP\Desktop\PROJETS\tp1_streamlit
```

Créer et activer un environnement virtuel :

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

Si PowerShell bloque l'activation du script, utiliser l'Invite de commandes :

```bat
.venv\Scripts\activate.bat
```

Installer les dépendances :

```powershell
python -m pip install --upgrade pip
python -m pip install streamlit pandas numpy scikit-learn requests
```

## Exécution

Avec l'environnement virtuel actif, lancer l'application depuis la racine du projet :

```powershell
python -m streamlit run TP1_app.py
```

Puis ouvrir l'adresse affichée dans le terminal, généralement :

```text
http://localhost:8501
```

## Utilisation

### Films similaires

1. Ouvrir l'onglet **Films similaires**.
2. Sélectionner un film.
3. Choisir le nombre de recommandations.
4. Cliquer sur **Trouver des films similaires**.

### Recommandations pour un utilisateur

1. Ouvrir l'onglet **Recommandations pour un utilisateur**.
2. Sélectionner un identifiant utilisateur.
3. Choisir le nombre de recommandations.
4. Cliquer sur **Recommander des films**.

Les utilisateurs sont recommandés à partir des films qu'ils ont notés avec une note supérieure ou égale à 4. Les films déjà vus sont exclus des résultats.

## Structure du projet

```text
tp1_streamlit/
|-- TP1_app.py       # Application Streamlit
|-- README.md        # Documentation du projet
`-- ml-100k/         # Jeu de données MovieLens 100k
```

## Jeu de données

Le projet utilise MovieLens 100k :

- 100 000 évaluations
- 943 utilisateurs
- 1 682 films

Les données sont déjà incluses dans le dossier `ml-100k`. Si le dossier est supprimé, l'application tente de télécharger automatiquement l'archive depuis GroupLens à son prochain démarrage.

## Résolution des problèmes

**Streamlit n'est pas reconnu**

Utiliser `python -m streamlit` au lieu de `streamlit`, ou vérifier que l'environnement virtuel est actif.

**Le dataset ne se charge pas**

Exécuter l'application depuis la racine du projet afin que le chemin `ml-100k` soit correct :

```powershell
cd C:\Users\HP\Desktop\PROJETS\tp1_streamlit
python -m streamlit run TP1_app.py
```

**Le port 8501 est déjà utilisé**

```powershell
python -m streamlit run TP1_app.py --server.port 8502
```
