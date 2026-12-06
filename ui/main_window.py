from pathlib import Path

from PySide6.QtCore import QObject, Signal, QTimer
from PySide6.QtGui import QAction, QCloseEvent
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QSpinBox,
    QSystemTrayIcon,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from config.settings import Settings
from core.mouse_listener import TripleClickListener
from core.shortcut_manager import ShortcutManager
from core.text_processor import character_count
from core.timing_controller import Progress, Status
from core.typing_engine import TypingEngine
from ui.settings_dialog import SettingsDialog


class EngineSignals(QObject):
    progress = Signal(object)
    completed = Signal()
    stopped = Signal()


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.settings_store = Settings()
        self.values = self.settings_store.load()
        self.engine: TypingEngine | None = None
        self.shortcut_manager = ShortcutManager()
        self.triple_listener: TripleClickListener | None = None
        self.countdown_remaining = 0
        self.countdown_timer = QTimer(self)
        self.countdown_timer.timeout.connect(self._countdown_tick)
        self.signals = EngineSignals()
        self.signals.progress.connect(self._on_progress)
        self.signals.completed.connect(self._on_completed)
        self.signals.stopped.connect(self._on_stopped)

        self.setWindowTitle("Human Typing Automation")
        self.resize(
            int(self.values["window_width"]),
            int(self.values["window_height"]),
        )
        self._build_ui()
        self._register_shortcuts()
        self._configure_triple_click()
        self._update_character_count()

        if self.values["start_minimized"]:
            QTimer.singleShot(0, self.hide)

    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)

        editor_group = QGroupBox("Text to type")
        editor_layout = QVBoxLayout(editor_group)
        self.text_editor = QTextEdit()
        self.text_editor.setPlaceholderText("Enter or paste text here...")
        self.text_editor.textChanged.connect(self._update_character_count)
        editor_layout.addWidget(self.text_editor)

        self.character_label = QLabel("0 characters")
        file_layout = QHBoxLayout()
        load_button = QPushButton("Load .txt")
        clear_button = QPushButton("Clear")
        load_button.clicked.connect(self._load_text)
        clear_button.clicked.connect(self.text_editor.clear)
        file_layout.addWidget(load_button)
        file_layout.addWidget(clear_button)
        file_layout.addStretch()
        file_layout.addWidget(self.character_label)
        editor_layout.addLayout(file_layout)

        side = QVBoxLayout()
        config = QGroupBox("Typing Configuration")
        form = QFormLayout(config)
        self.duration = QSpinBox()
        self.duration.setRange(1, 86400)
        self.duration.setValue(int(self.values["target_duration"]))
        self.duration.setSuffix(" seconds")
        self.duration.valueChanged.connect(self._update_character_count)
        self.humanization = QComboBox()
        self.humanization.addItems(["low", "medium", "high"])
        self.humanization.setCurrentText(self.values["humanization"])
        self.countdown = QSpinBox()
        self.countdown.setRange(0, 30)
        self.countdown.setValue(int(self.values["countdown"]))
        form.addRow("Target duration:", self.duration)
        form.addRow("Humanization:", self.humanization)
        form.addRow("Countdown:", self.countdown)

        controls = QGroupBox("Automation Controls")
        controls_layout = QHBoxLayout(controls)
        self.start_button = QPushButton("START")
        self.pause_button = QPushButton("PAUSE")
        self.stop_button = QPushButton("STOP")
        self.restart_button = QPushButton("RESTART")
        self.start_button.clicked.connect(self.start_typing)
        self.pause_button.clicked.connect(self.toggle_pause)
        self.stop_button.clicked.connect(self.stop_typing)
        self.restart_button.clicked.connect(self.restart_typing)
        self.pause_button.setEnabled(False)
        self.stop_button.setEnabled(False)
        self.restart_button.setEnabled(False)
        controls_layout.addWidget(self.start_button)
        controls_layout.addWidget(self.pause_button)
        controls_layout.addWidget(self.stop_button)
        controls_layout.addWidget(self.restart_button)

        monitoring = QGroupBox("Live Monitoring")
        monitor_layout = QFormLayout(monitoring)
        self.status_label = QLabel("Ready")
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.typed_label = QLabel("0")
        self.remaining_label = QLabel("0")
        self.elapsed_label = QLabel("0.0 s")
        self.remaining_time_label = QLabel("0.0 s")
        self.cps_label = QLabel("0.0 chars/s")
        monitor_layout.addRow("Status:", self.status_label)
        monitor_layout.addRow(self.progress_bar)
        monitor_layout.addRow("Characters typed:", self.typed_label)
        monitor_layout.addRow("Remaining:", self.remaining_label)
        monitor_layout.addRow("Elapsed:", self.elapsed_label)
        monitor_layout.addRow("Estimated remaining:", self.remaining_time_label)
        monitor_layout.addRow("Current speed:", self.cps_label)

        settings_button = QPushButton("Settings")
        settings_button.clicked.connect(self._open_settings)
        side.addWidget(config)
        side.addWidget(controls)
        side.addWidget(monitoring)
        side.addWidget(settings_button)

        root.addWidget(editor_group, 3)
        root.addLayout(side, 2)
        self._add_tray()

    def _add_tray(self) -> None:
        self.tray = QSystemTrayIcon(self)
        self.tray.setToolTip("Human Typing Automation")
        menu = self.tray.contextMenu()
        if menu is None:
            from PySide6.QtGui import QIcon
            menu = None
        restore_action = QAction("Show", self)
        restore_action.triggered.connect(self.showNormal)
        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(self._quit_application)
        from PySide6.QtWidgets import QMenu
        menu = QMenu(self)
        menu.addAction(restore_action)
        menu.addAction(quit_action)
        self.tray.setContextMenu(menu)
        self.tray.activated.connect(
            lambda reason: self.showNormal() if reason == QSystemTrayIcon.Trigger else None
        )
        self.tray.show()

    def _load_text(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Load Text", "", "Text files (*.txt);;All files (*.*)"
        )
        if not path:
            return
        try:
            self.text_editor.setPlainText(
                Path(path).read_text(encoding="utf-8")
            )
        except (OSError, UnicodeDecodeError) as error:
            QMessageBox.warning(self, "Load failed", str(error))

    def _update_character_count(self) -> None:
        text = self.text_editor.toPlainText()
        count = character_count(text)
        duration = self.duration.value()
        estimated = duration if count else 0
        self.character_label.setText(
            f"{count} characters | estimated: {estimated:.0f} s"
        )
        self.remaining_label.setText(str(count))
        if self.engine is None:
            self.progress_bar.setValue(0)

    def _register_shortcuts(self) -> None:
        bindings = {
            self.values["activation_shortcut"]: lambda: QTimer.singleShot(0, self.start_typing),
            self.values["pause_shortcut"]: lambda: QTimer.singleShot(0, self.toggle_pause),
            self.values["stop_shortcut"]: lambda: QTimer.singleShot(0, self.stop_typing),
        }
        if not self.shortcut_manager.register_multiple(bindings):
            QMessageBox.warning(
                self,
                "Shortcut conflict",
                "One or more keyboard shortcuts could not be registered.",
            )

    def _configure_triple_click(self) -> None:
        if self.triple_listener is not None:
            self.triple_listener.stop()
            self.triple_listener = None
        if self.values["triple_click"]:
            self.triple_listener = TripleClickListener(
                float(self.values["triple_click_interval"]),
                lambda: QTimer.singleShot(0, self.start_typing),
            )
            self.triple_listener.start()

    def _open_settings(self) -> None:
        dialog = SettingsDialog(self.values, self)
        if dialog.exec():
            changes = dialog.values()
            self.values.update(changes)
            self.humanization.setCurrentText(changes["humanization"])
            self.countdown.setValue(changes["countdown"])
            self._save_settings()
            self._register_shortcuts()
            self._configure_triple_click()

    def _save_settings(self) -> None:
        self.values["target_duration"] = self.duration.value()
        self.values["humanization"] = self.humanization.currentText()
        self.values["countdown"] = self.countdown.value()
        self.values["window_width"] = self.width()
        self.values["window_height"] = self.height()
        if not self.settings_store.save(self.values):
            QMessageBox.warning(self, "Settings", "Could not save preferences.")

    def start_typing(self) -> None:
        if self.engine is not None and self.engine.is_running:
            return
        text = self.text_editor.toPlainText()
        if not text:
            QMessageBox.warning(self, "No text", "Enter or load text before starting.")
            return

        self.countdown_remaining = self.countdown.value()
        if self.countdown_remaining > 0:
            self.status_label.setText(f"Countdown: {self.countdown_remaining}")
            self.countdown_timer.start(1000)
            self.start_button.setEnabled(False)
        else:
            self._begin_engine(text)

    def _countdown_tick(self) -> None:
        self.countdown_remaining -= 1
        if self.countdown_remaining <= 0:
            self.countdown_timer.stop()
            self._begin_engine(self.text_editor.toPlainText())
        else:
            self.status_label.setText(f"Countdown: {self.countdown_remaining}")

    def _begin_engine(self, text: str) -> None:
        count = character_count(text)
        minimum = count * TypingEngine.MIN_DELAY
        requested = float(self.duration.value())
        if requested < minimum:
            QMessageBox.warning(
                self,
                "Duration adjusted",
                f"The text requires at least {minimum:.1f} seconds "
                "for reliable keystroke timing. The engine will use that duration.",
            )
            requested = minimum

        self.engine = TypingEngine(
            text,
            requested,
            self.humanization.currentText(),
            progress_callback=self.signals.progress.emit,
            completed_callback=self.signals.completed.emit,
            stopped_callback=self.signals.stopped.emit,
        )
        self.status_label.setText("Typing")
        self.pause_button.setEnabled(True)
        self.stop_button.setEnabled(True)
        self.restart_button.setEnabled(True)
        self.start_button.setEnabled(False)
        self.engine.start()

    def toggle_pause(self) -> None:
        if self.engine is None or not self.engine.is_running:
            return
        paused = self.engine.toggle_pause()
        self.status_label.setText("Paused" if paused else "Typing")
        self.pause_button.setText("RESUME" if paused else "PAUSE")

    def stop_typing(self) -> None:
        if self.countdown_timer.isActive():
            self.countdown_timer.stop()
            self.status_label.setText("Stopped")
            self.start_button.setEnabled(True)
            return
        if self.engine is not None:
            self.engine.stop()

    def restart_typing(self) -> None:
        if self.engine is None:
            self.start_typing()
            return
        text = self.text_editor.toPlainText()
        if not text:
            return
        self.engine.stop()
        self._begin_engine(text)

    def _on_progress(self, progress: Progress) -> None:
        percent = int(progress.index * 100 / progress.total) if progress.total else 0
        self.progress_bar.setValue(percent)
        self.typed_label.setText(str(progress.index))
        self.remaining_label.setText(str(progress.total - progress.index))
        self.elapsed_label.setText(f"{progress.elapsed:.1f} s")
        self.remaining_time_label.setText(f"{progress.remaining:.1f} s")
        self.cps_label.setText(f"{progress.cps:.1f} chars/s")

    def _on_completed(self) -> None:
        self.status_label.setText("Completed")
        self.progress_bar.setValue(100)
        self._reset_controls()

    def _on_stopped(self) -> None:
        self.status_label.setText("Stopped")
        self._reset_controls()

    def _reset_controls(self) -> None:
        self.start_button.setEnabled(True)
        self.pause_button.setEnabled(False)
        self.pause_button.setText("PAUSE")
        self.stop_button.setEnabled(False)
        self.restart_button.setEnabled(False)

    def _quit_application(self) -> None:
        if self.engine is not None:
            self.engine.stop()
        if self.triple_listener is not None:
            self.triple_listener.stop()
        self.shortcut_manager.unregister_all()
        self._save_settings()
        QApplication.quit()

    def closeEvent(self, event: QCloseEvent) -> None:
        event.accept()
        self._quit_application()
