from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
    QSpinBox,
    QComboBox,
)


class SettingsDialog(QDialog):
    def __init__(self, values: dict, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Automation Settings")
        self.setMinimumWidth(430)
        layout = QFormLayout(self)

        self.activation = QLineEdit(values["activation_shortcut"])
        self.pause = QLineEdit(values["pause_shortcut"])
        self.stop = QLineEdit(values["stop_shortcut"])
        self.humanization = QComboBox()
        self.humanization.addItems(["low", "medium", "high"])
        self.humanization.setCurrentText(values["humanization"])
        self.countdown = QSpinBox()
        self.countdown.setRange(0, 30)
        self.countdown.setValue(int(values["countdown"]))
        self.triple_click = QCheckBox("Enable triple-click activation")
        self.triple_click.setChecked(bool(values["triple_click"]))
        self.triple_interval = QSpinBox()
        self.triple_interval.setRange(300, 3000)
        self.triple_interval.setSingleStep(100)
        self.triple_interval.setValue(int(values["triple_click_interval"] * 1000))
        self.triple_interval.setSuffix(" ms")
        self.minimized = QCheckBox("Start minimized to tray")
        self.minimized.setChecked(bool(values["start_minimized"]))
        self.sound = QCheckBox("Enable sound notifications")
        self.sound.setChecked(bool(values["sound_notifications"]))

        layout.addRow("Activation shortcut:", self.activation)
        layout.addRow("Pause/resume shortcut:", self.pause)
        layout.addRow("Emergency stop shortcut:", self.stop)
        layout.addRow("Humanization:", self.humanization)
        layout.addRow("Countdown:", self.countdown)
        layout.addRow("", self.triple_click)
        layout.addRow("Triple-click interval:", self.triple_interval)
        layout.addRow("", self.minimized)
        layout.addRow("", self.sound)

        buttons = QDialogButtonBox(
            QDialogButtonBox.Save | QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def values(self) -> dict:
        return {
            "activation_shortcut": self.activation.text().strip().lower(),
            "pause_shortcut": self.pause.text().strip().lower(),
            "stop_shortcut": self.stop.text().strip().lower(),
            "humanization": self.humanization.currentText(),
            "countdown": self.countdown.value(),
            "triple_click": self.triple_click.isChecked(),
            "triple_click_interval": self.triple_interval.value() / 1000.0,
            "start_minimized": self.minimized.isChecked(),
            "sound_notifications": self.sound.isChecked(),
        }
