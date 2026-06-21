from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
REPORT_PATH = ROOT / "rapport_mini_projet_chose.docx"


RULES = [
    ("R1", "vivant ET vole ET plume ET marin", "mouette"),
    ("R2", "vivant ET vole ET plume ET non marin", "aigle"),
    ("R3", "vivant ET vole ET non plume ET pique", "moustique"),
    ("R4", "vivant ET vole ET non plume ET non pique", "mouche"),
    ("R5", "vivant ET non vole ET domestique ET miaule", "chat"),
    ("R6", "vivant ET non vole ET domestique ET non miaule", "chien"),
    ("R7", "vivant ET non vole ET non domestique ET trompe", "elephant"),
    ("R8", "vivant ET non vole ET non domestique ET non trompe", "girafe"),
    ("R9", "non vivant ET roule ET jeu ET deux roues", "trottinette"),
    ("R10", "non vivant ET roule ET jeu ET non deux roues", "ballon"),
    ("R11", "non vivant ET roule ET non jeu ET roule sur route", "voiture"),
    ("R12", "non vivant ET roule ET non jeu ET non roule sur route", "train"),
    ("R13", "non vivant ET non roule ET meuble ET pour ranger", "armoire"),
    ("R14", "non vivant ET non roule ET meuble ET non pour ranger", "chaise"),
    ("R15", "non vivant ET non roule ET non meuble", "verre"),
]


def set_cell_text(cell, text, bold=False):
    paragraph = cell.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = paragraph.add_run(text)
    run.bold = bold
    run.font.size = Pt(9)


def add_table(document, headers, rows):
    table = document.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    header_cells = table.rows[0].cells
    for index, header in enumerate(headers):
        set_cell_text(header_cells[index], header, bold=True)

    for row in rows:
        cells = table.add_row().cells
        for index, value in enumerate(row):
            set_cell_text(cells[index], value)
    document.add_paragraph()


def add_heading(document, text, level=1):
    heading = document.add_heading(text, level=level)
    for run in heading.runs:
        run.font.color.rgb = RGBColor(18, 50, 63)


def add_bullets(document, items):
    for item in items:
        document.add_paragraph(item, style="List Bullet")


def build_report():
    document = Document()
    section = document.sections[0]
    section.top_margin = Cm(1.8)
    section.bottom_margin = Cm(1.8)
    section.left_margin = Cm(2)
    section.right_margin = Cm(2)

    styles = document.styles
    styles["Normal"].font.name = "Aptos"
    styles["Normal"].font.size = Pt(10.5)

    title = document.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("Rapport de mini-projet\nSysteme expert CHOSE")
    run.bold = True
    run.font.size = Pt(22)
    run.font.color.rgb = RGBColor(18, 50, 63)

    subtitle = document.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.add_run("Base directe - Chainages avant, arriere et mixte").italic = True

    add_heading(document, "1. Introduction")
    document.add_paragraph(
        "Ce mini-projet consiste a realiser un systeme expert capable de deduire "
        "une chose a partir d'une base de connaissances. La base choisie est la "
        "base CHOSE dans sa version directe."
    )
    document.add_paragraph(
        "Le projet implemente trois modes de raisonnement : le chainage avant, "
        "le chainage arriere et le chainage mixte. Le systeme peut donc partir "
        "des faits, partir d'une hypothese, ou combiner ces deux strategies."
    )

    add_heading(document, "2. Environnement technique")
    add_table(
        document,
        ["Element", "Choix"],
        [
            ("Langage", "Python 3.10.11"),
            ("Moteur de regles", "durable-rules 2.0.28"),
            ("Interface graphique", "PyQt6 6.11.0"),
            ("Tests", "pytest 9.0.3"),
        ],
    )

    add_heading(document, "3. Structure du projet")
    add_table(
        document,
        ["Fichier", "Role"],
        [
            ("main.py", "Point d'entree de l'application graphique"),
            ("src/chose_expert/knowledge_base.py", "Definition des attributs et des regles"),
            ("src/chose_expert/engine.py", "Moteur d'inference et regles durable-rules"),
            ("src/chose_expert/ui.py", "Interface graphique PyQt6"),
            ("tests/test_engine.py", "Tests automatiques du moteur"),
            ("requirements.txt", "Dependances Python"),
        ],
    )

    add_heading(document, "4. Base de connaissances")
    document.add_paragraph(
        "La base CHOSE directe utilisee contient 15 regles operationnelles. "
        "Chaque regle est de la forme : SI conditions ALORS chose = conclusion."
    )
    document.add_paragraph(
        "Attributs : vivant, vole, plume, marin, pique, domestique, miaule, "
        "trompe, roule, jeu, deux_roues, roule_sur_route, meuble, pour_ranger."
    )

    add_heading(document, "5. Regles utilisees")
    add_table(document, ["Regle", "Conditions", "Conclusion"], RULES)

    add_heading(document, "6. Fonctionnement des chainages")
    add_bullets(
        document,
        [
            "Chainage avant : l'utilisateur donne des faits, puis le moteur declenche les regles satisfaites.",
            "Chainage arriere : l'utilisateur choisit une hypothese, puis le systeme verifie les conditions de sa regle.",
            "Chainage mixte : le systeme filtre d'abord les regles compatibles, puis verifie une hypothese restante.",
        ],
    )
    document.add_paragraph(
        "Exemple : vivant, non vole, domestique et miaule declenchent R5, "
        "donc la conclusion est chose = chat."
    )

    add_heading(document, "7. Interface graphique")
    document.add_paragraph(
        "L'interface permet de repondre par Oui, Non ou Inconnu. Elle affiche "
        "les caracteristiques par groupes de trois questions utiles maximum. "
        "Apres validation d'un groupe, le systeme recalcule les regles compatibles "
        "et affiche le groupe suivant avec une transition animee. Quand une conclusion "
        "est trouvee, une photo locale associee a la chose deduite est affichee."
    )
    add_table(
        document,
        ["Element", "Description"],
        [
            ("Oui / Non / Inconnu", "Choix possibles pour chaque caracteristique"),
            ("Suivant", "Valide le groupe courant et affiche le groupe suivant"),
            ("Reinitialiser", "Vide les reponses et recommence une consultation"),
            ("Photo", "Affiche l'image locale correspondant a la conclusion"),
            ("Trace", "Affiche les faits connus et la regle declenchee"),
        ],
    )

    add_heading(document, "8. Resultats obtenus")
    document.add_paragraph(
        "Les tests automatiques valident les 15 conclusions de la base CHOSE : "
        "mouette, aigle, moustique, mouche, chat, chien, elephant, girafe, "
        "trottinette, ballon, voiture, train, armoire, chaise et verre."
    )
    document.add_paragraph(
        "Les tests verifient aussi le chainage arriere et le chainage mixte."
    )
    document.add_paragraph("Resultat des tests : 6 passed.")

    add_heading(document, "9. Limites et ameliorations possibles")
    add_bullets(
        document,
        [
            "Le systeme ne gere pas encore les reponses incertaines.",
            "La base de connaissances est fixe dans le code Python.",
            "Les regles pourraient etre chargees depuis un fichier JSON ou CSV.",
            "La trace de consultation pourrait etre exportee en PDF ou texte.",
        ],
    )

    add_heading(document, "10. Conclusion")
    document.add_paragraph(
        "Le projet realise un systeme expert fonctionnel base sur la base CHOSE "
        "directe. Il utilise Python 3.10, durable-rules pour l'inference, PyQt6 "
        "pour l'interface et pytest pour la validation. Les chainages avant, "
        "arriere et mixte permettent de deduire ou verifier une chose selon "
        "plusieurs strategies."
    )

    document.save(REPORT_PATH)
    print(REPORT_PATH)


if __name__ == "__main__":
    build_report()
