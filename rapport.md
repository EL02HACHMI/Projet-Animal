# Rapport de mini-projet : Systeme expert CHOSE

## 1. Introduction

Ce mini-projet consiste a realiser un systeme expert capable de deduire une chose a partir d'une base de connaissances. La base choisie est la base **CHOSE** dans sa version directe, ou chaque regle associe directement un ensemble de faits a une conclusion.

L'objectif principal est de mettre en oeuvre un raisonnement par **chainage avant**, puis de completer le systeme avec un **chainage arriere** et un **chainage mixte**. Le systeme peut donc partir des faits pour aller vers une conclusion, partir d'une hypothese pour verifier ses conditions, ou combiner les deux approches.

## 2. Environnement technique

Le projet est developpe en Python avec les outils suivants :

| Element | Choix |
|---|---|
| Langage | Python 3.10.11 |
| Moteur de regles | durable-rules 2.0.28 |
| Interface graphique | PyQt6 6.11.0 |
| Tests | pytest 9.0.3 |

Python 3.10 a ete retenu car `durable-rules` est plus stable avec les versions 3.9, 3.10 et 3.11 qu'avec les versions plus recentes de Python.

## 3. Structure du projet

Le projet est organise de la facon suivante :

| Fichier | Role |
|---|---|
| `main.py` | Point d'entree de l'application graphique |
| `src/chose_expert/knowledge_base.py` | Definition des attributs et des regles de la base CHOSE |
| `src/chose_expert/engine.py` | Moteur d'inference et declaration des regles `durable-rules` |
| `src/chose_expert/ui.py` | Interface graphique PyQt6 |
| `tests/test_engine.py` | Tests automatiques du moteur |
| `requirements.txt` | Dependances Python du projet |

## 4. Base de connaissances CHOSE

La base CHOSE directe utilisee contient 15 regles operationnelles. Chaque regle est de la forme :

```text
SI condition1 ET condition2 ET ... ALORS chose = conclusion
```

Les attributs utilises sont :

`vivant`, `vole`, `plume`, `marin`, `pique`, `domestique`, `miaule`, `trompe`, `roule`, `jeu`, `deux_roues`, `roule_sur_route`, `meuble`, `pour_ranger`.

## 5. Regles utilisees

| Regle | Conditions | Conclusion |
|---|---|---|
| R1 | vivant ET vole ET plume ET marin | mouette |
| R2 | vivant ET vole ET plume ET non marin | aigle |
| R3 | vivant ET vole ET non plume ET pique | moustique |
| R4 | vivant ET vole ET non plume ET non pique | mouche |
| R5 | vivant ET non vole ET domestique ET miaule | chat |
| R6 | vivant ET non vole ET domestique ET non miaule | chien |
| R7 | vivant ET non vole ET non domestique ET trompe | elephant |
| R8 | vivant ET non vole ET non domestique ET non trompe | girafe |
| R9 | non vivant ET roule ET jeu ET deux roues | trottinette |
| R10 | non vivant ET roule ET jeu ET non deux roues | ballon |
| R11 | non vivant ET roule ET non jeu ET roule sur route | voiture |
| R12 | non vivant ET roule ET non jeu ET non roule sur route | train |
| R13 | non vivant ET non roule ET meuble ET pour ranger | armoire |
| R14 | non vivant ET non roule ET meuble ET non pour ranger | chaise |
| R15 | non vivant ET non roule ET non meuble | verre |

## 6. Fonctionnement des chainages

Le chainage avant fonctionne en trois etapes :

1. L'utilisateur renseigne des faits dans l'interface, par exemple : `vivant = oui`, `vole = non`, `domestique = oui`, `miaule = oui`.
2. Le moteur d'inference envoie ces faits au moteur `durable-rules`.
3. Si toutes les conditions d'une regle sont satisfaites, la regle se declenche et produit la conclusion.

Exemple :

```text
Faits : vivant, non vole, domestique, miaule
Regle declenchee : R5
Conclusion : chose = chat
```

L'application affiche aussi la trace du raisonnement, c'est-a-dire les faits connus et la regle qui a permis d'obtenir la conclusion.

Le chainage arriere part d'une hypothese choisie par l'utilisateur, par exemple `chat`. Le systeme recupere la regle qui conclut `chat`, puis pose uniquement les questions necessaires pour verifier cette hypothese. Si une condition est contredite, l'hypothese est rejetee.

Le chainage mixte commence par une phase de chainage avant pour filtrer les regles compatibles avec les faits deja connus. Ensuite, il choisit une hypothese parmi les conclusions restantes et la verifie comme en chainage arriere.

## 7. Interface graphique

L'interface PyQt6 permet de repondre aux questions par `Oui`, `Non` ou `Inconnu`. Elle guide l'utilisateur par groupes de trois questions utiles maximum. Apres validation d'un groupe, le systeme calcule les regles encore compatibles et affiche le groupe suivant avec une animation de transition. Quand une conclusion est trouvee, une photo locale associee a la chose deduite est affichee.

Boutons disponibles :

| Bouton | Role |
|---|---|
| Suivant | Valide le groupe de questions courant et affiche le suivant |
| Reinitialiser | Vide les reponses et recommence une consultation |
| Photo | Affiche l'image locale correspondant a la conclusion |

## 8. Resultats obtenus

Les tests automatiques verifient que chaque combinaison de faits declenche la bonne regle. Les 15 conclusions attendues sont correctement deduites. Les tests verifient aussi le chainage arriere et le chainage mixte :

`mouette`, `aigle`, `moustique`, `mouche`, `chat`, `chien`, `elephant`, `girafe`, `trottinette`, `ballon`, `voiture`, `train`, `armoire`, `chaise`, `verre`.

Resultat des tests :

```text
6 passed
```

## 9. Limites

Le systeme actuel presente quelques limites :

- il ne gere pas les reponses incertaines ;
- il ne deduit qu'une conclusion finale de type `chose` ;
- la base de connaissances est fixe dans le code Python ;
- il n'y a pas encore d'export automatique de la trace du raisonnement.

## 10. Ameliorations possibles

Plusieurs ameliorations peuvent etre ajoutees :

- charger les regles depuis un fichier JSON ou CSV ;
- gerer des degres de certitude ;
- enrichir la base CHOSE avec plus d'objets ;
- exporter la consultation sous forme de fichier texte ou PDF ;
- ajouter une page d'administration pour modifier les regles depuis l'interface.

## 11. Conclusion

Le projet realise un systeme expert fonctionnel base sur la base CHOSE directe. Il utilise Python 3.10, `durable-rules` pour le moteur de regles, PyQt6 pour l'interface et pytest pour la validation. Les trois modes de raisonnement, avant, arriere et mixte, permettent de deduire ou verifier une chose selon plusieurs strategies.
