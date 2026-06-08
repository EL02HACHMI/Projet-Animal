import sys
from pathlib import Path

from PyQt6.QtWidgets import QApplication


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from chose_expert.ui import ExpertWindow


def save_window(window: ExpertWindow, path: Path) -> None:
    window.resize(980, 720)
    window.show()
    app.processEvents()
    pixmap = window.grab()
    pixmap.save(str(path))


if __name__ == "__main__":
    app = QApplication([])
    output_dir = ROOT / "screenshots"
    output_dir.mkdir(exist_ok=True)

    accueil = ExpertWindow()
    save_window(accueil, output_dir / "interface_accueil.png")
    accueil.close()

    exemple = ExpertWindow()
    exemple.facts.update({
        "vivant": True,
        "vole": False,
        "roule": False,
        "domestique": True,
        "miaule": True,
        "trompe": False,
    })
    exemple.refresh_question_card(animated=False)
    save_window(exemple, output_dir / "deduction_chat.png")
    exemple.close()
