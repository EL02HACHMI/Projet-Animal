from pathlib import Path

from PyQt6.QtCore import QEasingCurve, QParallelAnimationGroup, QPropertyAnimation, Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (
    QApplication,
    QComboBox,
    QFrame,
    QGraphicsOpacityEffect,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from .engine import infer_chose, missing_conditions, useful_unknown_attributes
from .knowledge_base import ATTRIBUTE_LABELS


ASSET_DIR = Path(__file__).resolve().parents[2] / "assets" / "images"


class ExpertWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Systeme expert - Base CHOSE")
        self.setMinimumSize(860, 640)

        self.facts: dict[str, bool] = {}
        self.current_inputs: dict[str, QComboBox] = {}
        self.step = 1
        self.animation = None

        central = QWidget()
        self.setCentralWidget(central)

        title = QLabel("Systeme expert - Base CHOSE directe")
        title.setObjectName("Title")

        subtitle = QLabel(
            "Reponds aux questions utiles par groupes de trois, puis laisse le moteur deduire la chose."
        )
        subtitle.setObjectName("Subtitle")

        self.progress_label = QLabel()
        self.progress_label.setObjectName("Progress")
        self.progress_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.question_card = QFrame()
        self.question_card.setObjectName("QuestionCard")
        self.question_layout = QVBoxLayout(self.question_card)
        self.question_layout.setContentsMargins(18, 16, 18, 18)
        self.question_layout.setSpacing(12)

        self.opacity_effect = QGraphicsOpacityEffect(self.question_card)
        self.question_card.setGraphicsEffect(self.opacity_effect)
        self.opacity_effect.setOpacity(1)

        self.next_button = QPushButton("Suivant")
        self.next_button.clicked.connect(self.on_next)

        reset_button = QPushButton("Reinitialiser")
        reset_button.setObjectName("SecondaryButton")
        reset_button.clicked.connect(self.on_reset)

        buttons = QHBoxLayout()
        buttons.addStretch(1)
        buttons.addWidget(reset_button)
        buttons.addWidget(self.next_button)

        self.result_label = QLabel("Resultat : en attente")
        self.result_label.setObjectName("Result")
        self.result_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.guidance_label = QLabel()
        self.guidance_label.setObjectName("Guidance")
        self.guidance_label.setWordWrap(True)

        self.trace = QTextEdit()
        self.trace.setReadOnly(True)
        self.trace.setPlaceholderText("La trace du raisonnement apparaitra ici.")

        layout = QVBoxLayout(central)
        layout.setContentsMargins(24, 22, 24, 24)
        layout.setSpacing(16)
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addWidget(self.progress_label)
        layout.addWidget(self.question_card)
        layout.addLayout(buttons)
        layout.addWidget(self.result_label)
        layout.addWidget(self.guidance_label)
        layout.addWidget(self.trace, 1)

        self.setStyleSheet(
            """
            QWidget {
                font-family: Segoe UI, Arial, sans-serif;
                font-size: 13px;
                color: #202124;
                background: #f7f8fa;
            }
            QLabel#Title {
                font-size: 24px;
                font-weight: 700;
                color: #12323f;
            }
            QLabel#Subtitle {
                color: #53636b;
            }
            QLabel#Progress {
                color: #155e75;
                background: #e7f4f7;
                border: 1px solid #c2dce4;
                border-radius: 6px;
                padding: 8px;
                font-weight: 700;
            }
            QFrame#QuestionCard {
                background: #ffffff;
                border: 1px solid #ccd5da;
                border-radius: 8px;
            }
            QLabel#StepTitle {
                font-size: 16px;
                font-weight: 700;
                color: #12323f;
                background: transparent;
            }
            QLabel#QuestionText {
                color: #26343a;
                background: transparent;
            }
            QLabel#ConclusionText {
                font-size: 22px;
                font-weight: 800;
                color: #12323f;
                background: transparent;
            }
            QFrame#PhotoFrame {
                background: #ffffff;
                border: 1px solid #d9e1e5;
                border-radius: 8px;
            }
            QLabel#Photo {
                background: #f2f4f6;
                border-radius: 6px;
            }
            QLabel#PhotoCaption {
                color: #12323f;
                font-size: 15px;
                font-weight: 800;
                background: transparent;
            }
            QLabel#Result {
                background: #ffffff;
                border: 1px solid #ccd5da;
                border-radius: 6px;
                padding: 14px;
                font-size: 17px;
                font-weight: 700;
            }
            QLabel#Guidance {
                color: #31424a;
                background: #eef6f8;
                border: 1px solid #c7dce3;
                border-radius: 6px;
                padding: 10px;
            }
            QComboBox, QTextEdit {
                background: #ffffff;
                border: 1px solid #c9d2d8;
                border-radius: 5px;
                padding: 6px;
            }
            QPushButton {
                background: #155e75;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 8px 18px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #0f4f63;
            }
            QPushButton#SecondaryButton {
                background: #52636b;
            }
            QPushButton:disabled {
                background: #9bacb4;
            }
            """
        )

        self.refresh_question_card(animated=False)

    def on_next(self) -> None:
        unanswered = [
            ATTRIBUTE_LABELS[key]
            for key, combo in self.current_inputs.items()
            if combo.currentData() is None
        ]
        if unanswered:
            self.guidance_label.setText(
                "Complete les questions visibles avant de passer au groupe suivant."
            )
            self.shake_card()
            return

        for key, combo in self.current_inputs.items():
            self.facts[key] = combo.currentData()

        result = infer_chose(self.facts)
        self.trace.setPlainText(self._format_trace(result))
        if result.chose:
            self.result_label.setText(f"Resultat : {result.chose}")
            self.guidance_label.setText(
                "Conclusion trouvee. La trace indique la regle declenchee."
            )
        else:
            self.result_label.setText("Resultat : aucune chose deduite pour le moment")
            self.step += 1

        self.refresh_question_card(animated=True)

    def on_reset(self) -> None:
        self.facts.clear()
        self.current_inputs.clear()
        self.step = 1
        self.result_label.setText("Resultat : en attente")
        self.trace.clear()
        self.refresh_question_card(animated=True)

    def refresh_question_card(self, animated: bool) -> None:
        if animated:
            self.fade_out_then_rebuild()
        else:
            self.populate_question_card()
            self.update_guidance()

    def fade_out_then_rebuild(self) -> None:
        animation = QPropertyAnimation(self.opacity_effect, b"opacity")
        animation.setDuration(170)
        animation.setStartValue(1)
        animation.setEndValue(0)
        animation.setEasingCurve(QEasingCurve.Type.InOutQuad)
        animation.finished.connect(self.fade_in_after_rebuild)
        self.animation = animation
        animation.start()

    def fade_in_after_rebuild(self) -> None:
        self.populate_question_card()
        self.update_guidance()

        start_position = self.question_card.pos()
        self.question_card.move(start_position.x() + 34, start_position.y())

        fade = QPropertyAnimation(self.opacity_effect, b"opacity")
        fade.setDuration(320)
        fade.setStartValue(0)
        fade.setEndValue(1)
        fade.setEasingCurve(QEasingCurve.Type.OutCubic)

        slide = QPropertyAnimation(self.question_card, b"pos")
        slide.setDuration(320)
        slide.setStartValue(self.question_card.pos())
        slide.setEndValue(start_position)
        slide.setEasingCurve(QEasingCurve.Type.OutCubic)

        group = QParallelAnimationGroup()
        group.addAnimation(fade)
        group.addAnimation(slide)
        self.animation = group
        group.start()

    def shake_card(self) -> None:
        base_position = self.question_card.pos()
        animation = QPropertyAnimation(self.question_card, b"pos")
        animation.setDuration(260)
        animation.setKeyValueAt(0, base_position)
        animation.setKeyValueAt(0.2, base_position + self._offset(10))
        animation.setKeyValueAt(0.4, base_position + self._offset(-10))
        animation.setKeyValueAt(0.6, base_position + self._offset(6))
        animation.setKeyValueAt(0.8, base_position + self._offset(-4))
        animation.setKeyValueAt(1, base_position)
        animation.setEasingCurve(QEasingCurve.Type.InOutSine)
        self.animation = animation
        animation.start()

    def populate_question_card(self) -> None:
        self.clear_layout(self.question_layout)
        self.current_inputs = {}

        result = infer_chose(self.facts)
        next_questions = useful_unknown_attributes(self.facts, limit=3)

        if result.chose:
            self.result_label.setText(f"Resultat : {result.chose}")
            self.add_card_title("Conclusion")
            conclusion_layout = QHBoxLayout()
            conclusion_layout.setSpacing(24)
            illustration = self.build_illustration(result.chose)
            if illustration is not None:
                conclusion_layout.addWidget(illustration, 0, Qt.AlignmentFlag.AlignVCenter)

            conclusion = QLabel(f"La chose deduite est : {result.chose}")
            conclusion.setObjectName("ConclusionText")
            conclusion.setAlignment(Qt.AlignmentFlag.AlignCenter)
            conclusion.setWordWrap(True)
            conclusion_layout.addWidget(conclusion, 1, Qt.AlignmentFlag.AlignVCenter)

            self.question_layout.addLayout(conclusion_layout)
            self.next_button.setDisabled(True)
            self.progress_label.setText("Consultation terminee")
            return

        if not result.compatible_rules:
            self.add_card_title("Contradiction")
            message = QLabel(
                "Les reponses donnees ne correspondent a aucune regle de la base CHOSE."
            )
            message.setObjectName("QuestionText")
            message.setWordWrap(True)
            self.question_layout.addWidget(message)
            self.next_button.setDisabled(True)
            self.progress_label.setText("Aucune regle compatible")
            return

        self.next_button.setEnabled(True)
        self.progress_label.setText(
            f"Etape {self.step} - {len(result.compatible_rules)} conclusion(s) encore possible(s)"
        )
        self.add_card_title(f"Questions utiles - groupe {self.step}")

        for key in next_questions:
            row = QHBoxLayout()
            label = QLabel(ATTRIBUTE_LABELS[key])
            label.setObjectName("QuestionText")
            label.setWordWrap(True)

            combo = QComboBox()
            combo.addItem("Inconnu", None)
            combo.addItem("Oui", True)
            combo.addItem("Non", False)
            combo.setMinimumWidth(180)
            self.current_inputs[key] = combo

            row.addWidget(label, 1)
            row.addWidget(combo)
            self.question_layout.addLayout(row)

        if not next_questions:
            message = QLabel("Toutes les questions utiles ont deja ete renseignees.")
            message.setObjectName("QuestionText")
            self.question_layout.addWidget(message)
            self.next_button.setDisabled(True)

        self.question_layout.addStretch(1)

    def add_card_title(self, text: str) -> None:
        title = QLabel(text)
        title.setObjectName("StepTitle")
        self.question_layout.addWidget(title)

    def build_illustration(self, chose: str) -> QWidget | None:
        image_path = self.find_image_path(chose)
        if image_path is None:
            return None

        pixmap = QPixmap(str(image_path))
        if pixmap.isNull():
            return None

        image_label = QLabel()
        image_label.setObjectName("Photo")
        image_label.setFixedSize(220, 155)
        image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        image_label.setPixmap(self.center_crop(pixmap, 220, 155))

        caption = QLabel(chose)
        caption.setObjectName("PhotoCaption")
        caption.setAlignment(Qt.AlignmentFlag.AlignCenter)

        frame = QFrame()
        frame.setObjectName("PhotoFrame")
        frame.setFixedSize(246, 205)
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(12, 12, 12, 10)
        layout.setSpacing(8)
        layout.addWidget(image_label, alignment=Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(caption)
        return frame

    def find_image_path(self, chose: str) -> Path | None:
        for extension in (".jpg", ".png", ".jpeg"):
            image_path = ASSET_DIR / f"{chose}{extension}"
            if image_path.exists():
                return image_path
        return None

    def center_crop(self, pixmap: QPixmap, width: int, height: int) -> QPixmap:
        scaled = pixmap.scaled(
            width,
            height,
            Qt.AspectRatioMode.KeepAspectRatioByExpanding,
            Qt.TransformationMode.SmoothTransformation,
        )
        x = max(0, (scaled.width() - width) // 2)
        y = max(0, (scaled.height() - height) // 2)
        return scaled.copy(x, y, width, height)

    def update_guidance(self) -> None:
        result = infer_chose(self.facts)
        if result.chose:
            self.guidance_label.setText(
                f"Conclusion trouvee : {result.chose}. La trace du raisonnement est affichee."
            )
            self.trace.setPlainText(self._format_trace(result))
            return

        if not result.compatible_rules:
            self.guidance_label.setText(
                "Aucune conclusion possible avec ces faits. Clique sur Reinitialiser pour recommencer."
            )
            return

        possible = ", ".join(rule.conclusion for rule in result.compatible_rules[:6])
        if len(result.compatible_rules) > 6:
            possible += ", ..."
        questions = [
            ATTRIBUTE_LABELS[key].replace(" ?", "")
            for key in useful_unknown_attributes(self.facts, limit=3)
        ]
        self.guidance_label.setText(
            "Prochain groupe : "
            + " ; ".join(questions)
            + f". Conclusions possibles : {possible}."
        )

    def clear_layout(self, layout: QVBoxLayout) -> None:
        while layout.count():
            item = layout.takeAt(0)
            child_layout = item.layout()
            widget = item.widget()
            if child_layout is not None:
                self.clear_layout(child_layout)
            if widget is not None:
                widget.deleteLater()

    def _offset(self, x_value: int):
        return self.question_card.pos().__class__(x_value, 0)

    def _format_trace(self, result) -> str:
        lines = ["Faits connus :"]
        if result.facts:
            for key, value in result.facts.items():
                lines.append(f"- {ATTRIBUTE_LABELS[key]} {'Oui' if value else 'Non'}")
        else:
            lines.append("- Aucun fait renseigne.")

        lines.append("")
        lines.append("Chainage avant :")
        if result.fired_rules:
            for rule in result.fired_rules:
                conditions = " ET ".join(
                    f"{'' if value else 'non '}{key}"
                    for key, value in rule.conditions.items()
                )
                lines.append(
                    f"- {rule.rule_id} : SI {conditions} ALORS chose = {rule.conclusion}"
                )
        else:
            lines.append("- Aucune regle complete ne correspond encore aux faits fournis.")
            if result.compatible_rules:
                lines.append("")
                lines.append("Regles encore possibles :")
                for rule in result.compatible_rules[:5]:
                    missing = missing_conditions(rule, result.facts)
                    missing_text = ", ".join(
                        f"{ATTRIBUTE_LABELS[key]} = {'Oui' if value else 'Non'}"
                        for key, value in missing.items()
                    )
                    lines.append(f"- {rule.rule_id} vers {rule.conclusion} : {missing_text}")
            else:
                lines.append("- Les reponses donnent une contradiction avec toute la base.")

        return "\n".join(lines)


def run_app() -> int:
    app = QApplication([])
    window = ExpertWindow()
    window.show()
    return app.exec()
