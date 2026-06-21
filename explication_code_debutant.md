# Explication detaillee du code pour debutant Python

## 1. Objectif du projet

Ce projet est une application Python qui realise un petit systeme expert. L'utilisateur repond a des questions sur une chose, puis le programme utilise une base de regles pour deduire la conclusion : `chat`, `chien`, `voiture`, `train`, etc.

Le projet contient trois grandes parties :

- la base de connaissances, qui contient les caracteristiques et les regles ;
- le moteur d'inference, qui applique les regles en chainage avant, arriere ou mixte ;
- l'interface graphique, qui permet a l'utilisateur de repondre aux questions.

## 2. Organisation generale des dossiers

```text
Mini projet Animal/
├── main.py
├── requirements.txt
├── README.md
├── rapport.md
├── rapport_mini_projet_chose.docx
├── explication_code_debutant.md
├── assets/
│   └── images/
├── scripts/
├── src/
│   └── chose_expert/
│       ├── __init__.py
│       ├── knowledge_base.py
│       ├── engine.py
│       └── ui.py
└── tests/
    └── test_engine.py
```

Les dossiers `.venv`, `.pytest_cache` et `__pycache__` ne sont pas expliques en detail car ils sont generes automatiquement.

## 3. Fichier `requirements.txt`

Ce fichier contient les bibliotheques externes necessaires au projet.

```text
durable-rules==2.0.28
PyQt6==6.11.0
pytest==9.0.3
```

Explication :

- `durable-rules` est le moteur de regles utilise pour declencher les deductions.
- `PyQt6` sert a creer l'interface graphique.
- `pytest` sert a lancer les tests automatiques.

Quand on execute :

```powershell
pip install -r requirements.txt
```

Python lit ce fichier et installe les bonnes versions des bibliotheques.

## 4. Fichier `main.py`

Ce fichier est le point de depart du programme.

```python
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from chose_expert.ui import run_app

if __name__ == "__main__":
    raise SystemExit(run_app())
```

### Role du fichier

Le fichier `main.py` sert uniquement a lancer l'application graphique.

### Explication ligne par ligne

`import sys` donne acces a des informations sur l'interpreteur Python. Ici, il sert a modifier la liste des dossiers ou Python cherche les modules.

`from pathlib import Path` importe un outil moderne pour manipuler les chemins de fichiers.

`ROOT = Path(__file__).resolve().parent` recupere le dossier ou se trouve `main.py`.

`SRC = ROOT / "src"` construit le chemin vers le dossier `src`.

Le bloc :

```python
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))
```

ajoute le dossier `src` dans les chemins de recherche de Python. Ainsi, Python peut trouver le package `chose_expert`.

`from chose_expert.ui import run_app` importe la fonction qui lance l'interface graphique.

Le bloc :

```python
if __name__ == "__main__":
    raise SystemExit(run_app())
```

signifie : "si ce fichier est lance directement, demarre l'application".

## 5. Fichier `src/chose_expert/__init__.py`

```python
"""Systeme expert pour la base CHOSE directe."""

from .engine import InferenceResult, infer_chose

__all__ = ["InferenceResult", "infer_chose"]
```

Ce fichier transforme le dossier `chose_expert` en package Python.

Le point devant `.engine` signifie : "importe depuis le fichier `engine.py` du meme dossier".

`__all__` indique les elements principaux exposes par le package. Ici, on expose :

- `InferenceResult`, la classe qui represente le resultat d'une deduction ;
- `infer_chose`, la fonction principale du moteur.

## 6. Fichier `src/chose_expert/knowledge_base.py`

Ce fichier contient la base de connaissances. C'est ici que sont stockees les caracteristiques et les regles.

### Les imports

```python
from dataclasses import dataclass
```

`dataclass` permet de creer des petites classes qui servent surtout a stocker des donnees.

### Classe `Attribute`

```python
@dataclass(frozen=True)
class Attribute:
    key: str
    label: str
```

Cette classe represente une caracteristique.

Exemple :

```python
Attribute("vivant", "Est-ce vivant ?")
```

Ici :

- `key` est le nom interne utilise par le code ;
- `label` est le texte affiche dans l'interface.

`frozen=True` signifie que l'objet ne doit pas etre modifie apres sa creation.

### Classe `Rule`

```python
@dataclass(frozen=True)
class Rule:
    rule_id: str
    conditions: dict[str, bool]
    conclusion: str
```

Cette classe represente une regle du systeme expert.

Exemple :

```python
Rule(
    "R5",
    {"vivant": True, "vole": False, "domestique": True, "miaule": True},
    "chat",
)
```

Cette regle veut dire :

```text
SI vivant ET non vole ET domestique ET miaule ALORS chose = chat
```

`conditions` est un dictionnaire Python. Un dictionnaire associe une cle a une valeur :

```python
{"vivant": True, "vole": False}
```

Cela signifie :

- `vivant` vaut `True`, donc oui ;
- `vole` vaut `False`, donc non.

### Liste `ATTRIBUTES`

`ATTRIBUTES` contient toutes les caracteristiques possibles :

```python
ATTRIBUTES = [
    Attribute("vivant", "Est-ce vivant ?"),
    Attribute("vole", "Est-ce que ca vole ?"),
    ...
]
```

L'interface utilise cette liste pour connaitre les questions possibles.

### Dictionnaire `ATTRIBUTE_LABELS`

```python
ATTRIBUTE_LABELS = {attribute.key: attribute.label for attribute in ATTRIBUTES}
```

Cette ligne cree automatiquement un dictionnaire.

Exemple de resultat :

```python
{
    "vivant": "Est-ce vivant ?",
    "vole": "Est-ce que ca vole ?"
}
```

Cela permet de retrouver rapidement le texte d'une question a partir de son nom interne.

### Liste `RULES`

`RULES` contient toutes les regles de la base CHOSE directe.

Chaque regle est un objet `Rule`. Par exemple :

```python
Rule(
    "R1",
    {"vivant": True, "vole": True, "plume": True, "marin": True},
    "mouette",
)
```

Cette regle signifie :

```text
SI vivant ET vole ET plume ET marin ALORS chose = mouette
```

### Dictionnaire `RULES_BY_ID`

```python
RULES_BY_ID = {rule.rule_id: rule for rule in RULES}
```

Ce dictionnaire permet de retrouver une regle rapidement avec son identifiant.

Exemple :

```python
RULES_BY_ID["R5"]
```

renvoie la regle qui conclut `chat`.

## 7. Fichier `src/chose_expert/engine.py`

Ce fichier contient le moteur d'inference. C'est la partie qui applique les regles et deduit la conclusion.

### Imports importants

```python
from uuid import uuid4
from durable.engine import MessageNotHandledException
from durable.lang import m, post, ruleset, when_all
```

`uuid4` sert a creer un identifiant unique pour chaque consultation.

`durable-rules` fournit :

- `ruleset`, qui declare un ensemble de regles ;
- `when_all`, qui declare les conditions d'une regle ;
- `m`, qui represente le message contenant les faits ;
- `post`, qui envoie les faits au moteur.

### Variables globales utiles

```python
_ATTRIBUTE_KEYS = {attribute.key for attribute in ATTRIBUTES}
```

Cette variable contient toutes les cles valides, par exemple `vivant`, `vole`, `plume`.

```python
_QUESTION_PRIORITY = [...]
```

Cette liste donne l'ordre dans lequel l'interface doit proposer les questions.

```python
_DURABLE_RESULTS: dict[str, list[str]] = {}
```

Ce dictionnaire stocke temporairement les regles declenchees par `durable-rules`.

### Classe `InferenceResult`

```python
@dataclass(frozen=True)
class InferenceResult:
    facts: dict[str, bool]
    chose: str | None
    fired_rules: list[Rule]
    compatible_rules: list[Rule]
```

Cette classe represente le resultat d'une inference.

Elle contient :

- `facts` : les faits connus ;
- `chose` : la conclusion trouvee, ou `None` si aucune conclusion n'est trouvee ;
- `fired_rules` : les regles declenchees ;
- `compatible_rules` : les regles encore possibles.

`str | None` signifie que la valeur peut etre une chaine de caracteres ou rien.

### Fonction `_remember_result`

```python
def _remember_result(context, rule_id: str) -> None:
    request_id = context.m.request_id
    _DURABLE_RESULTS.setdefault(request_id, []).append(rule_id)
```

Cette fonction est appelee quand une regle se declenche.

Elle recupere l'identifiant de la consultation, puis ajoute l'identifiant de la regle declenchee dans `_DURABLE_RESULTS`.

### Declaration des regles `durable-rules`

```python
with ruleset("chose_directe"):
    @when_all((m.vivant == True) & (m.vole == True) & ...)
    def r1(context):
        _remember_result(context, "R1")
```

Le bloc `with ruleset("chose_directe")` declare un ensemble de regles appele `chose_directe`.

Chaque regle est declaree avec `@when_all`.

Exemple :

```python
@when_all((m.vivant == True) & (m.vole == False) & (m.domestique == True) & (m.miaule == True))
def r5(context):
    _remember_result(context, "R5")
```

Cela signifie :

```text
SI vivant ET non vole ET domestique ET miaule ALORS declencher R5
```

La conclusion `chat` est ensuite retrouvee grace a `RULES_BY_ID`.

### Fonction `infer_chose`

```python
def infer_chose(raw_facts: dict[str, bool | None]) -> InferenceResult:
```

C'est la fonction principale du **chainage avant**.

Elle prend en entree des faits, par exemple :

```python
{
    "vivant": True,
    "vole": False,
    "domestique": True,
    "miaule": True,
}
```

Puis elle :

1. nettoie les faits avec `_clean_facts` ;
2. cherche les regles encore compatibles avec `_find_compatible_rules` ;
3. envoie les faits a `durable-rules` avec `_run_durable_rules` ;
4. recupere la conclusion ;
5. retourne un objet `InferenceResult`.

### Fonction `infer_backward`

```python
def infer_backward(goal: str, raw_facts: dict[str, bool | None]) -> InferenceResult:
```

Cette fonction realise le **chainage arriere**. Elle part d'une hypothese, par exemple `chat`, puis elle cherche la regle qui conclut `chat`.

Ensuite, elle verifie les conditions de cette regle avec les faits connus.

Trois cas sont possibles :

- toutes les conditions sont vraies : l'hypothese est prouvee ;
- une condition est fausse : l'hypothese est rejetee ;
- certaines conditions manquent : le systeme doit poser d'autres questions.

### Fonction `infer_mixed`

```python
def infer_mixed(raw_facts: dict[str, bool | None]) -> InferenceResult:
```

Cette fonction realise le **chainage mixte**.

Elle fonctionne en deux phases :

1. phase avant : elle filtre les regles compatibles avec les faits connus ;
2. phase arriere : elle choisit une hypothese restante et verifie les conditions manquantes.

Le chainage mixte est donc un compromis entre le chainage avant et le chainage arriere.

### Fonction `missing_conditions`

```python
def missing_conditions(rule: Rule, facts: dict[str, bool]) -> dict[str, bool]:
```

Cette fonction indique quelles conditions manquent pour qu'une regle puisse se declencher.

Exemple :

Si la regle est :

```text
SI vivant ET non vole ET domestique ET miaule ALORS chat
```

et que l'utilisateur a deja repondu :

```python
{"vivant": True}
```

alors il manque :

```python
{"vole": False, "domestique": True, "miaule": True}
```

### Fonction `useful_unknown_attributes`

Cette fonction sert a l'interface graphique.

Elle choisit les prochaines questions utiles a afficher en chainage avant, avec une limite de 3 questions.

```python
return [key for key in _QUESTION_PRIORITY if key in useful_keys][:limit]
```

Cette ligne signifie :

- parcours les caracteristiques dans l'ordre de priorite ;
- garde seulement celles qui sont utiles ;
- limite le resultat a `limit`, donc 3 par defaut.

### Fonction `_clean_facts`

Cette fonction supprime les valeurs invalides ou inconnues.

Elle garde seulement les faits dont la valeur est un booleen (`True` ou `False`).

### Fonction `_find_compatible_rules`

Cette fonction regarde quelles regles ne sont pas en contradiction avec les faits deja connus.

Exemple :

Si l'utilisateur dit :

```python
{"vivant": True}
```

les regles d'objets non vivants sont eliminees.

### Fonctions `backward_unknown_attributes` et `mixed_unknown_attributes`

Ces deux fonctions servent a choisir les questions visibles dans l'interface.

`backward_unknown_attributes` choisit les conditions manquantes pour verifier une hypothese.

`mixed_unknown_attributes` choisit les questions du chainage mixte : au debut, il filtre comme le chainage avant ; ensuite, il pose les questions necessaires pour verifier une hypothese.

### Fonction `_run_durable_rules`

Cette fonction envoie les faits au moteur `durable-rules`.

```python
post("chose_directe", payload)
```

Si aucune regle n'est declenchee, `durable-rules` peut lever une exception `MessageNotHandledException`. Le code la capture pour eviter que l'application plante.

## 8. Fichier `src/chose_expert/ui.py`

Ce fichier contient l'interface graphique.

Il utilise PyQt6, une bibliotheque qui permet de creer des fenetres, boutons, textes, listes deroulantes et animations.

L'interface contient un choix de mode :

- `Chainage avant` ;
- `Chainage arriere` ;
- `Chainage mixte`.

En chainage arriere, l'utilisateur choisit aussi une hypothese a verifier, par exemple `chat`.

### Imports principaux

```python
from PyQt6.QtWidgets import QApplication, QComboBox, QLabel, QMainWindow, QPushButton
```

Ces classes representent des composants graphiques :

- `QApplication` : application Qt ;
- `QMainWindow` : fenetre principale ;
- `QLabel` : texte ou image ;
- `QComboBox` : liste deroulante ;
- `QPushButton` : bouton.

### Variable `ASSET_DIR`

```python
ASSET_DIR = Path(__file__).resolve().parents[2] / "assets" / "images"
```

Cette ligne construit le chemin vers le dossier des images.

Quand la conclusion est `chat`, le programme cherche par exemple :

```text
assets/images/chat.jpg
```

### Classe `ExpertWindow`

```python
class ExpertWindow(QMainWindow):
```

Cette classe represente la fenetre principale de l'application.

Elle herite de `QMainWindow`, donc elle possede toutes les fonctionnalites d'une fenetre PyQt.

### Methode `__init__`

`__init__` est appelee automatiquement quand on cree la fenetre.

Elle prepare :

- le titre de la fenetre ;
- les variables internes ;
- les labels ;
- le panneau des questions ;
- les boutons ;
- la zone de trace ;
- le style visuel.

Exemple de variables :

```python
self.facts: dict[str, bool] = {}
self.current_inputs: dict[str, QComboBox] = {}
self.step = 1
self.animation = None
```

`self.facts` stocke les reponses deja validees par l'utilisateur.

`self.current_inputs` stocke les listes deroulantes actuellement visibles.

`self.step` indique le numero du groupe de questions.

Les listes deroulantes `self.mode_combo` et `self.target_combo` servent a choisir le type de chainage et l'hypothese du chainage arriere.

### Methode `on_next`

Cette methode est appelee quand l'utilisateur clique sur `Suivant`.

Elle fait trois choses :

1. verifier que les questions visibles ont une reponse ;
2. ajouter les reponses dans `self.facts` ;
3. demander au moteur si une conclusion peut etre deduite.

Si une question visible n'est pas remplie, le panneau bouge avec une animation de refus :

```python
self.shake_card()
```

### Methode `on_reset`

Cette methode recommence la consultation depuis le debut.

Elle vide :

- les faits ;
- les questions visibles ;
- la trace ;
- le resultat.

### Methodes d'animation

Le fichier contient trois methodes importantes pour l'animation :

- `fade_out_then_rebuild` ;
- `fade_in_after_rebuild` ;
- `shake_card`.

`fade_out_then_rebuild` fait disparaitre doucement le panneau.

`fade_in_after_rebuild` reconstruit le panneau et le fait reapparaitre avec un glissement.

`shake_card` fait bouger le panneau de gauche a droite quand l'utilisateur oublie de repondre.

### Methodes `current_mode`, `selected_goal` et `evaluate_result`

`current_mode` lit le mode choisi dans l'interface.

`selected_goal` lit l'hypothese choisie pour le chainage arriere.

`evaluate_result` appelle la bonne fonction du moteur selon le mode :

- `infer_chose` pour le chainage avant ;
- `infer_backward` pour le chainage arriere ;
- `infer_mixed` pour le chainage mixte.

### Methode `populate_question_card`

Cette methode reconstruit le contenu du panneau principal.

Elle peut afficher trois cas :

1. une conclusion trouvee ;
2. une contradiction ;
3. un groupe de questions.

Quand une conclusion est trouvee, elle affiche :

- le titre `Conclusion` ;
- une photo ;
- le texte `La chose deduite est : ...`.

Quand aucune conclusion n'est encore trouvee, elle affiche jusqu'a 3 questions utiles.

### Methodes pour les images

`build_illustration` construit le bloc image.

`find_image_path` cherche une image locale.

`center_crop` redimensionne et recadre l'image pour qu'elle soit bien centree dans le cadre.

### Methode `update_guidance`

Cette methode met a jour le message d'aide sous le resultat.

Elle indique :

- les prochaines questions ;
- les conclusions encore possibles ;
- ou la conclusion finale.

### Methode `_format_trace`

Cette methode construit le texte de la trace du raisonnement.

Elle affiche :

- les faits connus ;
- la regle declenchee ;
- ou les regles encore possibles.

### Fonction `run_app`

```python
def run_app() -> int:
    app = QApplication([])
    window = ExpertWindow()
    window.show()
    return app.exec()
```

Cette fonction cree l'application, cree la fenetre, l'affiche, puis lance la boucle d'evenements Qt.

La boucle d'evenements est ce qui permet a l'application de rester ouverte et de reagir aux clics.

## 9. Fichier `tests/test_engine.py`

Ce fichier contient les tests automatiques.

Les tests permettent de verifier que le moteur fonctionne encore apres des modifications.

### Preparation du chemin

```python
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))
```

Comme dans `main.py`, ce code permet a Python de trouver le dossier `src`.

### Test des 15 regles

```python
def test_all_direct_rules_infer_expected_chose():
```

Ce test verifie que chaque combinaison de faits donne la bonne conclusion.

Exemple :

```python
({"vivant": True, "vole": False, "domestique": True, "miaule": True}, "chat")
```

Le test appelle :

```python
result = infer_chose(facts)
```

puis verifie :

```python
assert result.chose == expected_chose
```

Si la conclusion est mauvaise, le test echoue.

### Test des faits partiels

```python
def test_partial_facts_do_not_trigger_final_conclusion():
```

Ce test verifie que le moteur ne conclut pas trop vite.

Avec seulement :

```python
{"vivant": True, "vole": True}
```

il est impossible de savoir si c'est une mouette, un aigle, un moustique ou une mouche.

Donc `result.chose` doit etre `None`.

### Test du guidage des questions

```python
def test_guided_question_order_follows_compatible_rules():
```

Ce test verifie que l'interface recoit bien les bonnes questions utiles.

Par exemple, au debut :

```python
useful_unknown_attributes({})
```

renvoie :

```python
["vivant", "vole", "roule"]
```

### Tests du chainage arriere et mixte

Le fichier teste aussi que :

- `infer_backward("chat", faits)` prouve bien l'hypothese quand les faits correspondent a R5 ;
- `infer_backward("chat", faits)` rejette l'hypothese si une condition contredit R5 ;
- `infer_mixed` commence par filtrer les regles, puis choisit une hypothese a verifier.

## 10. Dossier `assets/images`

Ce dossier contient les photos affichees dans l'interface.

Exemples :

```text
chat.jpg
chien.jpg
voiture.jpg
train.jpg
```

Quand le moteur deduit `chat`, l'interface cherche `chat.jpg`.

Le fichier `ATTRIBUTIONS.md` contient les sources et licences des images.

## 11. Dossier `scripts`

Le dossier `scripts` contient des outils utiles pour generer des documents ou preparer les images.

### `build_report_docx.py`

Ce script genere le rapport Word du mini-projet.

Il utilise la bibliotheque `python-docx`.

### `download_photos.py`

Ce script telecharge des photos depuis Wikimedia Commons.

Il utilise l'API publique de Wikimedia pour trouver des images.

### `replace_selected_photos.py`

Ce script remplace certaines photos par des images plus lisibles.

### `capture_ui.py`

Ce script sert a capturer l'interface pour faire des images de verification. Il n'est pas necessaire pour lancer l'application.

## 12. Fichier `.gitignore`

Ce fichier indique quels fichiers ne doivent pas etre suivis par Git.

Exemples :

```text
.venv/
__pycache__/
.pytest_cache/
*.pyc
```

Ces fichiers sont generes automatiquement et ne doivent pas etre partages comme du code source.

## 13. Comment le programme fonctionne du debut a la fin

Voici le chemin complet d'une consultation :

1. L'utilisateur lance `python main.py`.
2. `main.py` appelle `run_app`.
3. `run_app` cree la fenetre `ExpertWindow`.
4. L'interface affiche jusqu'a 3 questions utiles.
5. L'utilisateur repond puis clique sur `Suivant`.
6. `on_next` ajoute les reponses dans `self.facts`.
7. Selon le mode choisi, l'interface appelle `infer_chose`, `infer_backward` ou `infer_mixed`.
8. Le moteur renvoie une conclusion, une hypothese a verifier ou une contradiction.
9. L'interface affiche le resultat, la trace et la photo correspondante si une conclusion est trouvee.

## 14. Exemple complet : deduction du chat

L'utilisateur repond :

```python
{
    "vivant": True,
    "vole": False,
    "domestique": True,
    "miaule": True,
}
```

Le moteur compare ces faits aux regles.

Il trouve la regle R5 :

```text
SI vivant ET non vole ET domestique ET miaule ALORS chose = chat
```

La conclusion est donc :

```text
chat
```

L'interface affiche :

- `Resultat : chat` ;
- la trace de la regle R5 ;
- la photo `assets/images/chat.jpg`.

## 15. Notions Python importantes utilisees dans le projet

### Dictionnaire

Un dictionnaire associe une cle a une valeur.

```python
{"vivant": True, "vole": False}
```

### Liste

Une liste contient plusieurs elements dans un ordre.

```python
["vivant", "vole", "roule"]
```

### Classe

Une classe est un modele pour creer des objets.

```python
class ExpertWindow(QMainWindow):
```

### Fonction

Une fonction est un bloc de code reutilisable.

```python
def infer_chose(raw_facts):
    ...
```

### Objet `self`

Dans une classe, `self` represente l'objet courant.

Exemple :

```python
self.facts = {}
```

veut dire : "la fenetre garde un dictionnaire de faits".

### Booleen

Un booleen vaut soit :

```python
True
False
```

Dans ce projet, `True` signifie oui et `False` signifie non.

## 16. Conclusion

Le projet est organise de maniere classique :

- `knowledge_base.py` contient les donnees du systeme expert ;
- `engine.py` contient les trois raisonnements : avant, arriere et mixte ;
- `ui.py` contient l'interface ;
- `main.py` lance le programme ;
- `tests/test_engine.py` verifie que les deductions sont correctes.

Cette separation rend le projet plus facile a comprendre, tester et modifier.
