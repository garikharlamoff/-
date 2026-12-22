import sys
from PyQt6.QtCore import QUrl, Qt
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QSlider, QLabel, QFileDialog,
    QLineEdit, QFormLayout, QMessageBox
)


def fmt(ms: int) -> str:
    s = ms // 1000
    return f"{s // 60:02d}:{s % 60:02d}"


# ---------- Окно регистрации (Новогодний стиль) ----------
class RegisterWindow(QWidget):
    def __init__(self, on_success=None, parent=None):
        super().__init__(parent)
        self.on_success = on_success
        self.setWindowTitle(" Новогодняя регистрация")
        self.setFixedSize(390, 440)
        self.setWindowFlags(Qt.WindowType.Window)

        self.setStyleSheet("""
            QWidget {
                background: qlineargradient(
                    x1: 0, y1: 0, x2: 1, y2: 1,
                    stop: 0 #081511,
                    stop: 0.5 #0f261e,
                    stop: 1 #09171b
                );
                color: #f4f7f5;
                font-family: 'Segoe UI', 'Arial', sans-serif;
                font-size: 13px;
            }
            QLabel {
                color: #dbe8e2;
                font-size: 13px;
                font-weight: 500;
                background: transparent;
            }
            QLabel#title {
                font-size: 20px;
                font-weight: 700;
                color: #ffd700;
                padding-bottom: 8px;
                border-bottom: 1px solid rgba(255, 215, 0, 0.25);
            }
            QLineEdit {
                background-color: rgba(18, 43, 35, 0.85);
                color: #ffffff;
                border: 1px solid #2b5949;
                border-radius: 10px;
                padding: 10px 12px;
                selection-background-color: #c41e3a;
            }
            QLineEdit:focus {
                border: 1.5px solid #ffd700;
                background-color: #16362b;
            }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #d92638, stop:1 #9e1120);
                color: #ffffff;
                border: 1px solid #ff6b7a;
                border-radius: 10px;
                padding: 11px;
                font-size: 14px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #f02e42, stop:1 #b81425);
                border: 1px solid #ffd700;
            }
            QPushButton:pressed {
                background-color: #7a0c18;
            }
            QPushButton#cancelBtn {
                background-color: #132e25;
                color: #b8d1c7;
                border: 1px solid #2b5949;
            }
            QPushButton#cancelBtn:hover {
                background-color: #1b4034;
                border-color: #7dd3fc;
                color: #ffffff;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 28, 28, 28)
        layout.setSpacing(14)

        title = QLabel(" Создать аккаунт ")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        form = QFormLayout()
        form.setSpacing(12)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)

        self.username = QLineEdit()
        self.username.setPlaceholderText("Имя пользователя")
        form.addRow("Логин:", self.username)

        self.email = QLineEdit()
        self.email.setPlaceholderText("email@example.com")
        form.addRow("Email:", self.email)

        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.password.setPlaceholderText("••••••••")
        form.addRow("Пароль:", self.password)

        self.confirm = QLineEdit()
        self.confirm.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm.setPlaceholderText("••••••••")
        form.addRow("Повтор:", self.confirm)

        layout.addLayout(form)
        layout.addSpacing(10)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)

        cancel_btn = QPushButton("Отмена")
        cancel_btn.setObjectName("cancelBtn")
        cancel_btn.clicked.connect(self.close)

        reg_btn = QPushButton(" Зарегистрироваться")
        reg_btn.clicked.connect(self.try_register)

        btn_row.addWidget(cancel_btn)
        btn_row.addWidget(reg_btn)
        layout.addLayout(btn_row)

        layout.addStretch()

    def try_register(self):
        user = self.username.text().strip()
        email = self.email.text().strip()
        pwd = self.password.text()
        conf = self.confirm.text()

        if not user or not email or not pwd:
            QMessageBox.warning(self, "Ошибка", "Заполните все поля")
            return
        if pwd != conf:
            QMessageBox.warning(self, "Ошибка", "Пароли не совпадают")
            return
        if len(pwd) < 6:
            QMessageBox.warning(self, "Ошибка", "Пароль должен быть не короче 6 символов")
            return

        QMessageBox.information(self, "С праздником!", f"Аккаунт «{user}» успешно создан! ")
        if self.on_success:
            self.on_success(user)
        self.close()


# ---------- Главное окно плеера (Новогодний стиль) ----------
class AudioDemo(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(" Новогодний аудиоплеер")
        self.resize(470, 250)

        self.is_registered = False
        self.current_user = None

        self.setStyleSheet("""
            QWidget {
                background: qlineargradient(
                    x1: 0, y1: 0, x2: 1, y2: 1,
                    stop: 0 #071410,
                    stop: 0.55 #0e261e,
                    stop: 1 #0b1c26
                );
                color: #f4f7f5;
                font-family: 'Segoe UI', 'Arial', sans-serif;
                font-size: 13px;
            }
            QLabel {
                color: #e8f5ef;
                font-size: 14px;
                font-weight: 500;
                padding: 6px 4px;
                background: transparent;
            }
            QPushButton {
                background-color: #132e25;
                color: #e8f5ef;
                border: 1px solid #2b5949;
                border-radius: 10px;
                padding: 8px 16px;
                font-size: 14px;
                font-weight: 500;
                min-width: 48px;
            }
            QPushButton:hover {
                background-color: #1b4235;
                border: 1px solid #ffd700;
                color: #ffd700;
            }
            QPushButton:pressed {
                background-color: #0d211b;
            }
            QPushButton#playBtn {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #d92638, stop:1 #9e1120);
                color: #ffffff;
                border: 1px solid #ff7583;
                font-size: 16px;
                font-weight: bold;
                min-width: 60px;
            }
            QPushButton#playBtn:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #f02e42, stop:1 #b81425);
                border: 1.5px solid #ffd700;
            }
            QPushButton#playBtn:pressed {
                background-color: #7a0c18;
            }
            QPushButton#loginBtn {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #f5c724, stop:1 #d49b17);
                color: #091712;
                border: 1px solid #fff099;
                font-weight: 700;
            }
            QPushButton#loginBtn:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ffe066, stop:1 #eab325);
            }
            QPushButton#loginBtn:disabled {
                background: rgba(25, 65, 52, 0.7);
                color: #7dd3fc;
                border: 1px solid #387561;
            }
            /* Слайдеры в стиле ледяной гирлянды и красной ленты */
            QSlider::groove:horizontal {
                border: 1px solid #23473b;
                height: 6px;
                background: #0b1f18;
                border-radius: 3px;
            }
            QSlider::handle:horizontal {
                background: qradialgradient(
                    cx: 0.4, cy: 0.4, radius: 0.6,
                    fx: 0.4, fy: 0.4,
                    stop: 0 #fff7cc,
                    stop: 0.6 #ffd700,
                    stop: 1 #b8860b
                );
                border: 1px solid #ffffff;
                width: 16px;
                height: 16px;
                margin: -6px 0;
                border-radius: 9px;
            }
            QSlider::handle:horizontal:hover {
                background: #ffffff;
                border: 2px solid #ffd700;
            }
            QSlider::sub-page:horizontal {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #9e1120, stop:1 #e63946);
                border-radius: 3px;
            }
            QSlider::add-page:horizontal {
                background: #102921;
                border-radius: 3px;
            }
            /* Стилизация всплывающих окон QMessageBox */
            QMessageBox {
                background-color: #0e261e;
            }
            QMessageBox QLabel {
                color: #f4f7f5;
            }
        """)

        self.player = QMediaPlayer(self)
        self.audio = QAudioOutput(self)
        self.player.setAudioOutput(self.audio)
        self.audio.setVolume(0.7)

        root = QVBoxLayout(self)
        root.setContentsMargins(18, 18, 18, 18)
        root.setSpacing(14)

        # Верхняя строка с Login
        top_row = QHBoxLayout()
        self.info = QLabel(" Откройте праздничный трек")
        self.info.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.login_btn = QPushButton("Login")
        self.login_btn.setObjectName("loginBtn")
        self.login_btn.setFixedWidth(115)
        self.login_btn.clicked.connect(self.open_register)

        top_row.addWidget(self.info, stretch=1)
        top_row.addWidget(self.login_btn)
        root.addLayout(top_row)

        # Кнопки управления
        row = QHBoxLayout()
        row.setSpacing(10)
        open_btn = QPushButton(" Открыть…")
        self.play_btn = QPushButton("▶")
        self.play_btn.setObjectName("playBtn")
        stop_btn = QPushButton("⏹")
        row.addWidget(open_btn)
        row.addWidget(self.play_btn)
        row.addWidget(stop_btn)
        root.addLayout(row)

        self.seek = QSlider(Qt.Orientation.Horizontal)
        root.addWidget(self.seek)

        vol_row = QHBoxLayout()
        vol_row.setSpacing(10)
        vol_label = QLabel(" Громкость")
        vol_label.setFixedWidth(95)
        vol = QSlider(Qt.Orientation.Horizontal)
        vol.setRange(0, 100)
        vol.setValue(70)
        vol_row.addWidget(vol_label)
        vol_row.addWidget(vol)
        root.addLayout(vol_row)

        open_btn.clicked.connect(self.open_file)
        self.play_btn.clicked.connect(self.toggle)
        stop_btn.clicked.connect(self.player.stop)
        vol.valueChanged.connect(lambda v: self.audio.setVolume(v / 100))
        self.player.positionChanged.connect(self.on_position)
        self.player.durationChanged.connect(
            lambda d: self.seek.setRange(0, max(0, d))
        )
        self.seek.sliderMoved.connect(self.player.setPosition)

        self.register_window = None

    def open_register(self):
        if self.is_registered:
            return
        if self.register_window is None or not self.register_window.isVisible():
            self.register_window = RegisterWindow(on_success=self.on_registered)
            self.register_window.show()
        else:
            self.register_window.raise_()
            self.register_window.activateWindow()

    def on_registered(self, username: str):
        self.is_registered = True
        self.current_user = username
        self.login_btn.setText(f" {username}")
        self.login_btn.setEnabled(False)
        self.info.setText(f" С наступающим, {username}!")

    def open_file(self):
        if not self.is_registered:
            QMessageBox.warning(
                self,
                "Доступ запрещён",
                "Сначала зарегистрируйтесь,\nчтобы открывать аудиофайлы. "
            )
            return

        path, _ = QFileDialog.getOpenFileName(
            self, "Аудио", "", "Аудио (*.mp3 *.wav *.ogg *.flac *.m4a);;Все файлы (*)"
        )
        if path:
            self.player.setSource(QUrl.fromLocalFile(path))
            self.player.play()
            self.info.setText(f" {path.split('/')[-1]}")
            self.play_btn.setText("⏸")

    def toggle(self):
        if self.player.playbackState() == QMediaPlayer.PlaybackState.PlayingState:
            self.player.pause()
            self.play_btn.setText("▶")
        else:
            self.player.play()
            self.play_btn.setText("⏸")

    def on_position(self, pos):
        self.seek.blockSignals(True)
        self.seek.setValue(pos)
        self.seek.blockSignals(False)
        self.info.setText(f" {fmt(pos)} / {fmt(self.player.duration())}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = AudioDemo()
    w.show()
    sys.exit(app.exec())

