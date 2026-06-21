# Mini-projet Systeme Expert - Base CHOSE

Application Python pour deduire une chose a partir de la base de regles CHOSE directe.

## Installation

Activer l'environnement virtuel :

```powershell
.\.venv\Scripts\Activate.ps1
```

Installer les dependances si necessaire :

```powershell
pip install -r requirements.txt
```

## Lancer l'application

```powershell
python main.py
```

## Lancer les tests

```powershell
pytest
```

## Rapport

Le rapport du mini-projet est disponible ici :

```text
rapport_mini_projet_chose.docx
```

Un document d'explication du code pour debutant Python est aussi disponible :

```text
explication_code_debutant.docx
```

## Base choisie

La version directe de la base CHOSE est utilisee :

```text
SI vivant ET vole ET plume ET marin ALORS chose = mouette
SI vivant ET vole ET plume ET non marin ALORS chose = aigle
...
```

Le moteur propose trois modes de raisonnement : chainage avant, chainage arriere et chainage mixte. L'interface guide la consultation par groupes de trois questions utiles maximum, avec une animation de transition entre les groupes. Quand une conclusion est trouvee, une photo locale de la chose deduite est affichee.
