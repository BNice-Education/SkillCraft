"""Provides a dialog for creating and editing skills."""

import sqlite3

from dataclasses import replace

from PySide6.QtCore import Qt

from PySide6.QtWidgets import (
    QDialog,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QSpinBox,
    QDoubleSpinBox,
    QComboBox,
    QDialogButtonBox,
    QMessageBox,
    QFormLayout,
    QGridLayout,
    QVBoxLayout
)

from config import MIN_LEVEL, MAX_STARTING_LEVEL

from models.skill import Skill
from models.attribute import AttributeType

from services.skill_service import SkillService, SkillSummary


class SkillDialog(QDialog):

    def __init__(
        self,
        skill_service: SkillService,
        summary: SkillSummary | None = None,
        parent=None
    ) -> None:

        super().__init__(parent)

        self.skill_service = skill_service
        self.summary = summary

        self.attribute_rows: list[
            tuple[QComboBox, QDoubleSpinBox]
        ] = []

        self.setWindowTitle(
            "Create Skill" if summary is None else "Edit Skill"
        )

        self.setMinimumWidth(440)

        self._build_ui()

        if self.summary is not None:
            self._populate_fields()

        self._refresh_validation()

    def _build_ui(self) -> None:

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        form = QFormLayout()

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("e.g. Guitar")

        self.description_input = QPlainTextEdit()
        self.description_input.setMaximumHeight(100)
        self.description_input.setPlaceholderText(
            "Describe the skill you want to develop."
        )

        self.starting_level_input = QSpinBox()

        self.starting_level_input.setRange(
            MIN_LEVEL,
            MAX_STARTING_LEVEL
        )

        self.starting_level_input.setValue(MIN_LEVEL)

        form.addRow("Skill name:", self.name_input)

        form.addRow(
            "Description:",
            self.description_input
        )

        form.addRow(
            "Starting level:",
            self.starting_level_input
        )

        layout.addLayout(form)

        heading = QLabel("Attribute Assignments")
        heading.setObjectName("sectionTitle")

        layout.addWidget(heading)

        instructions = QLabel(
            "Select up to three attributes. "
            "Their combined weight must equal 100%."
        )

        instructions.setWordWrap(True)

        layout.addWidget(instructions)

        attribute_layout = QGridLayout()

        attribute_layout.addWidget(QLabel("Attribute"), 0, 0)
        attribute_layout.addWidget(QLabel("Weight"), 0, 1)

        for index in range(3):

            selector = QComboBox()
            selector.addItem("Not assigned", None)

            for attribute_type in AttributeType:

                selector.addItem(
                    attribute_type.value.title(),
                    attribute_type.value
                )

            weight_input = QDoubleSpinBox()
            weight_input.setRange(0.01, 100.0)
            weight_input.setDecimals(2)
            weight_input.setSingleStep(5)
            weight_input.setSuffix("%")
            weight_input.setValue(
                (100, 30, 20)[index]
            )

            self.attribute_rows.append(
                (selector, weight_input)
            )

            attribute_layout.addWidget(
                selector, index + 1, 0
            )

            attribute_layout.addWidget(
                weight_input, index + 1, 1
            )

            selector.currentIndexChanged.connect(
                self._refresh_validation
            )

            weight_input.valueChanged.connect(
                self._refresh_validation
            )

        attribute_layout.setColumnStretch(0, 1)

        layout.addLayout(attribute_layout)

        self.total_label = QLabel()

        self.validation_label = QLabel()
        self.validation_label.setWordWrap(True)

        self.validation_label.setTextFormat(
            Qt.TextFormat.PlainText
        )

        layout.addWidget(self.total_label)
        layout.addWidget(self.validation_label)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )

        self.save_button = buttons.button(
            QDialogButtonBox.StandardButton.Save
        )

        buttons.accepted.connect(self._save)
        buttons.rejected.connect(self.reject)

        layout.addWidget(buttons)

        self.name_input.textChanged.connect(
            self._refresh_validation
        )

    def _populate_fields(self) -> None:

        skill = self.summary.skill

        self.name_input.setText(skill.name)

        self.description_input.setPlainText(
            skill.description
        )

        self.starting_level_input.setValue(
            skill.starting_level
        )

        for row, weight in zip(
            self.attribute_rows,
            self.summary.attribute_weights
        ):

            selector, weight_input = row

            index = selector.findData(
                weight.attribute_type.value
            )

            selector.setCurrentIndex(index)

            weight_input.setValue(
                weight.weight * 100
            )

    def _selected_weights(
        self
    ) -> list[tuple[AttributeType, float]]:

        selections = []

        for selector, weight_input in self.attribute_rows:

            value = selector.currentData()

            if value is not None:

                selections.append(
                    (
                        AttributeType(value),
                        weight_input.value()
                    )
                )

        return selections

    def _refresh_validation(self) -> None:

        for selector, weight_input in self.attribute_rows:

            weight_input.setEnabled(
                selector.currentData() is not None
            )

        selections = self._selected_weights()

        total = round(
            sum(weight for _, weight in selections),
            2
        )

        self.total_label.setText(
            f"Total allocation: {total:g}% / 100%"
        )

        selected_types = [
            attribute_type
            for attribute_type, _ in selections
        ]

        if not self.name_input.text().strip():

            error = "Enter a skill name."

        elif not selections:

            error = "Select at least one attribute."

        elif len(set(selected_types)) != len(selected_types):

            error = "Attribute selections must be unique."

        elif total != 100:

            error = "Attribute weights must total 100%."

        else:

            error = ""

        self.validation_label.setText(error)

        self.save_button.setEnabled(not error)

    def _get_allocations(
        self
    ) -> dict[AttributeType, float]:

        return {
            attribute_type: percentage / 100
            for attribute_type, percentage
            in self._selected_weights()
        }

    def _save(self) -> None:

        self._refresh_validation()

        if not self.save_button.isEnabled():
            return

        name = self.name_input.text().strip()

        description = (
            self.description_input.toPlainText().strip()
        )

        starting_level = self.starting_level_input.value()

        allocations = self._get_allocations()

        try:

            if self.summary is None:

                skill = Skill(
                    name=name,
                    description=description,
                    starting_level=starting_level
                )

                self.skill_service.create_skill(
                    skill,
                    allocations
                )

            else:

                skill = replace(
                    self.summary.skill,
                    name=name,
                    description=description,
                    starting_level=starting_level
                )

                if not self.skill_service.update_skill(
                    skill,
                    allocations
                ):

                    raise ValueError(
                        "The skill could not be found."
                    )

        except (ValueError, sqlite3.Error) as error:

            QMessageBox.warning(
                self,
                "Unable to Save Skill",
                str(error)
            )

            return

        self.accept()