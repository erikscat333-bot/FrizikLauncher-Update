import sys
import os
import json
import uuid
import hashlib
import datetime
import random
import ctypes
import subprocess
import minecraft_launcher_lib
from PyQt6.QtCore import Qt, QTimer, QRectF, QUrl, QThread, pyqtSignal
from PyQt6.QtGui import QPainter, QColor, QBrush, QPixmap, QPainterPath, QDesktopServices
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QLineEdit,
    QLabel,
    QFrame,
    QStackedWidget,
    QTextEdit,
    QProgressBar,
    QFileDialog,
    QComboBox,
    QColorDialog,
    QCheckBox,
    QSizePolicy,
    QScrollArea
)

CONFIG_FILE = "frizik_config.json"

MOD_CATALOG = {
    "visuals": {
        "1.21.11": [],
        "1.21.4": [],
        "1.16.5": []
    },
    "cheats": {
        "1.21.11": [],
        "1.21.4": [],
        "1.16.5": []
    }
}

LOCALIZATIONS = {
    "English": {
        "menu_home": "⚡  Home",
        "menu_mods": "🧩  Visuals & Cheats",
        "menu_settings": "⚙️  Settings",
        "menu_title": "MENU",
        "dashboard": "DASHBOARD",
        "welcome": "Welcome to FrizikLauncher",
        "system_console": "SYSTEM CONSOLE",
        "username_placeholder": "Username",
        "play_btn": "PLAY",
        "ready": "Ready to launch",
        "launching": "Launching...",
        "settings_title": "LAUNCHER SETTINGS",
        "ui_color_heading": "Interface Accent Color",
        "lang_heading": "Language / Язык",
        "snow_heading": "Visual Effects",
        "snow_checkbox": "Enable Falling Snow Effect",
        "pick_color_btn": "Choose Custom Color",
        "mods_label": "Visuals & Cheats",
        "card_visuals_title": "Visuals",
        "card_cheats_title": "Cheats",
        "ms_login_btn": "Sign in with Microsoft",
        "offline_mode_label": "Cracked / Offline",
        "init_msg": "FrizikLauncher v2.5.0 initialized successfully.",
        "ready_msg": "Ready for gameplay launch.",
        "lang_changed": "Language changed to English.",
        "color_changed": "Interface UI accent color changed to",
        "avatar_updated": "Profile avatar image updated and saved.",
        "ms_login_prompt": "Opening official secure Microsoft login window...",
        "offline_selected": "Switched to Offline (Cracked) mode.",
        "online_selected": "Switched to Microsoft (Licensed) mode.",
        "launch_seq": "Starting launch sequence for player:",
        "checking_mods": "Checking version files...",
        "verifying_mods": "Installing / verifying Minecraft version files...",
        "downloading_libs": "Downloading game libraries...",
        "fetching_assets": "Fetching assets and version manifests...",
        "spawning_client": "Starting game client process...",
        "client_spawned": "Game client process successfully spawned.",
        "launch_complete": "Launch complete!",
        "return_ready": "Launcher returned to ready state."
    },
    "Русский": {
        "menu_home": "⚡  Главная",
        "menu_mods": "🧩  Визуал и Читы",
        "menu_settings": "⚙️  Настройки",
        "menu_title": "МЕНЮ",
        "dashboard": "ПАНЕЛЬ УПРАВЛЕНИЯ",
        "welcome": "Добро пожаловать в ФризикЛаунчер",
        "system_console": "СИСТЕМНАЯ КОНСОЛЬ",
        "username_placeholder": "Имя игрока",
        "play_btn": "ИГРАТЬ",
        "ready": "Готов к запуску",
        "launching": "Запуск...",
        "settings_title": "НАСТРОЙКИ ЛАУНЧЕРА",
        "ui_color_heading": "Цветовой акцент интерфейса",
        "lang_heading": "Язык / Language",
        "snow_heading": "Визуальные эффекты",
        "snow_checkbox": "Включить эффект падающего снега",
        "pick_color_btn": "Выбрать свой цвет",
        "mods_label": "Визуал и Читы",
        "card_visuals_title": "Визуал",
        "card_cheats_title": "Читы",
        "ms_login_btn": "Войти через Microsoft",
        "offline_mode_label": "Пиратка / Офлайн",
        "init_msg": "FrizikLauncher v2.5.0 успешно инициализирован.",
        "ready_msg": "Готов к запуску игры.",
        "lang_changed": "Язык изменен на Русский.",
        "color_changed": "Цветовой акцент интерфейса изменен на",
        "avatar_updated": "Аватар профиля успешно обновлен и сохранен.",
        "ms_login_prompt": "Открытие официального безопасного окна входа Microsoft...",
        "offline_selected": "Включен офлайн (пиратский) режим.",
        "online_selected": "Включен лицензионный режим Microsoft.",
        "launch_seq": "Запуск игры для игрока:",
        "checking_mods": "Проверка файлов версии...",
        "verifying_mods": "Установка / проверка файлов Minecraft...",
        "downloading_libs": "Загрузка библиотек игры...",
        "fetching_assets": "Получение манифестов и ассетов...",
        "spawning_client": "Запуск процесса игрового клиента...",
        "client_spawned": "Процесс клиента успешно запущен.",
        "launch_complete": "Запуск завершен!",
        "return_ready": "Лаунчер возвращен в готовность."
    }
}

def generate_offline_uuid(username: str) -> str:
    data = f"OfflinePlayer:{username}".encode("utf-8")
    md5_hash = bytearray(hashlib.md5(data).digest())
    md5_hash[6] = (md5_hash[6] & 0x0f) | 0x30
    md5_hash[8] = (md5_hash[8] & 0x3f) | 0x80
    return str(uuid.UUID(bytes=bytes(md5_hash)))

def enable_windows_blur(window):
    try:
        if sys.platform == "win32":
            hwnd = int(window.winId())
            class ACCENTPOLICY(ctypes.Structure):
                _fields_ = [
                    ("AccentState", ctypes.c_int),
                    ("AccentFlags", ctypes.c_int),
                    ("GradientColor", ctypes.c_int),
                    ("AnimationId", ctypes.c_int)
                ]
            class WINDOWCOMPOSITIONATTRIBDATA(ctypes.Structure):
                _fields_ = [
                    ("Attribute", ctypes.c_int),
                    ("Data", ctypes.c_void_p),
                    ("SizeOfData", ctypes.c_size_t)
                ]
            accent = ACCENTPOLICY()
            accent.AccentState = 3
            accent.GradientColor = 0x00000000
            data = WINDOWCOMPOSITIONATTRIBDATA()
            data.Attribute = 19
            data.Data = ctypes.cast(ctypes.pointer(accent), ctypes.c_void_p)
            data.SizeOfData = ctypes.sizeof(accent)
            ctypes.windll.user32.SetWindowCompositionAttribute(hwnd, ctypes.byref(data))
    except Exception as e:
        print(f"Blur effect could not be applied: {e}")

class MinecraftLaunchThread(QThread):
    status_signal = pyqtSignal(str)
    log_signal = pyqtSignal(str)
    progress_signal = pyqtSignal(int)
    finished_signal = pyqtSignal(bool, str)

    def __init__(self, version_id, username, offline_mode):
        super().__init__()
        self.version_id = version_id
        self.username = username
        self.offline_mode = offline_mode
        self._max_progress = 1

    def _set_status(self, text):
        self.status_signal.emit(text)

    def _set_progress(self, value):
        val = max(0, min(100, int(value)))
        self.progress_signal.emit(val)

    def run(self):
        try:
            mc_dir = minecraft_launcher_lib.utils.get_minecraft_directory()
            os.makedirs(mc_dir, exist_ok=True)
            self.log_signal.emit(f"Using game directory: {mc_dir}")

            callbacks = {
                "setStatus": self._set_status,
                "setProgress": self._set_progress,
                "setMax": lambda m: setattr(self, "_max_progress", max(1, int(m)))
            }

            self.log_signal.emit(f"Installing/verifying Minecraft {self.version_id}...")
            minecraft_launcher_lib.install.install_minecraft_version(
                self.version_id,
                mc_dir,
                callback=callbacks
            )

            if self.offline_mode:
                clean_uuid = generate_offline_uuid(self.username).replace("-", "")
                options = {
                    "username": self.username,
                    "uuid": clean_uuid,
                    "token": "0",
                    "userType": "legacy",
                }
            else:
                options = {
                    "username": self.username,
                    "uuid": str(uuid.uuid4()).replace("-", ""),
                    "token": "",
                }

            self.status_signal.emit("Building launch command...")
            self.log_signal.emit(
                f"Launching as '{self.username}' ({'Cracked/Offline' if self.offline_mode else 'Online'})"
            )

            cmd = minecraft_launcher_lib.command.get_minecraft_command(
                self.version_id,
                mc_dir,
                options
            )

            self.progress_signal.emit(100)
            subprocess.Popen(cmd, cwd=mc_dir)
            self.finished_signal.emit(True, f"Minecraft {self.version_id} started!")
        except Exception as exc:
            self.finished_signal.emit(False, f"Launch failed: {exc}")

class ParticleCanvas(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.snowflakes = []
        self.snow_enabled = False
        
        for _ in range(45):
            self.snowflakes.append({
                "x": random.randint(0, 1000),
                "y": random.randint(0, 600),
                "size": random.randint(2, 4),
                "speed": random.uniform(0.5, 1.8),
                "drift": random.uniform(-0.4, 0.4)
            })

    def set_snow_enabled(self, enabled):
        self.snow_enabled = enabled
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()), 16, 16)
        painter.setClipPath(path)
        
        painter.fillRect(self.rect(), QColor(11, 16, 26, 180))

        if self.snow_enabled:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(QColor(255, 255, 255, 165)))
            
            safe_top = 44
            for flake in self.snowflakes:
                if flake["y"] < safe_top and flake["x"] > self.width() - 120:
                    continue
                painter.drawEllipse(QRectF(flake["x"], flake["y"], flake["size"], flake["size"]))

    def update_snow(self):
        if not self.snow_enabled:
            return
            
        w = self.width()
        h = self.height()
        if w <= 0 or h <= 0:
            return

        for flake in self.snowflakes:
            flake["y"] += flake["speed"]
            flake["x"] += flake["drift"]
            
            if flake["y"] > h:
                flake["y"] = -10
                flake["x"] = random.randint(0, w)
            if flake["x"] > w:
                flake["x"] = 0
            elif flake["x"] < 0:
                flake["x"] = w
                
        self.update()

class ClickableAvatar(QLabel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(48, 48)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setText("👤")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.parent_launcher = parent

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self.parent_launcher:
            self.parent_launcher.change_avatar_image()

class FrizikLauncher(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.resize(1020, 620)

        self.old_pos = None
        self.current_username = "Player"
        self.avatar_path = ""
        self.accent_color = "#00E676"
        self.current_lang = "English"
        self.snow_enabled = False
        self.is_offline_mode = True
        self.selected_visual_version = "1.21.4"
        self.selected_cheat_version = "1.21.4"
        self.active_mod_category = "visuals"
        self.enabled_mods = {
            "visuals": {
                "1.21.11": [],
                "1.21.4": [],
                "1.16.5": []
            },
            "cheats": {
                "1.21.11": [],
                "1.21.4": [],
                "1.16.5": []
            }
        }

        self.visual_version_btns = []
        self.visuals_versions_panel = None
        self.cheat_version_btns = []
        self.cheats_versions_panel = None
        self.mod_menu_card = None
        self.mod_menu_header = None
        self.mod_list_container = None
        self.mod_list_layout = None
        self.mod_checkboxes = []
        self.launch_thread = None

        self.load_config()

        central_widget = QWidget(self)
        self.setCentralWidget(central_widget)

        root_layout = QVBoxLayout(central_widget)
        root_layout.setContentsMargins(10, 10, 10, 10)

        self.main_frame = QFrame(central_widget)
        self.main_frame.setObjectName("MainFrame")
        root_layout.addWidget(self.main_frame)

        container_layout = QVBoxLayout(self.main_frame)
        container_layout.setContentsMargins(0, 0, 0, 0)

        self.particle_canvas = ParticleCanvas(self.main_frame)
        self.particle_canvas.set_snow_enabled(self.snow_enabled)
        container_layout.addWidget(self.particle_canvas)

        canvas_layout = QVBoxLayout(self.particle_canvas)
        canvas_layout.setContentsMargins(16, 12, 16, 16)
        canvas_layout.setSpacing(10)

        top_bar = QHBoxLayout()
        top_bar.addStretch()

        btn_minimize = QPushButton("—", self.particle_canvas)
        btn_minimize.setFixedSize(32, 32)
        btn_minimize.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        btn_minimize.setStyleSheet("""
            QPushButton {
                color: #8b949e;
                background: rgba(11, 16, 26, 0.75);
                border: none;
                border-radius: 6px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                color: #ffffff;
                background-color: rgba(255, 255, 255, 0.14);
                border-radius: 6px;
            }
        """)
        btn_minimize.clicked.connect(self.showMinimized)

        btn_close = QPushButton("✕", self.particle_canvas)
        btn_close.setFixedSize(32, 32)
        btn_close.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        btn_close.setStyleSheet("""
            QPushButton {
                color: #8b949e;
                background: rgba(11, 16, 26, 0.75);
                border: none;
                border-radius: 6px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                color: #ffffff;
                background-color: #e81123;
                border-radius: 6px;
            }
        """)
        btn_close.clicked.connect(self.close)

        top_bar.addWidget(btn_minimize)
        top_bar.addWidget(btn_close)
        canvas_layout.addLayout(top_bar)

        body_layout = QHBoxLayout()
        body_layout.setSpacing(18)

        self.sidebar = QFrame(self.particle_canvas)
        self.sidebar.setFixedWidth(230)

        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(14, 18, 14, 18)
        sidebar_layout.setSpacing(6)

        self.brand_label = QLabel("⚡ FRIZIK", self.sidebar)
        self.brand_label.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.brand_label.setStyleSheet("color: {0}; font-size: 20px; font-weight: 900; letter-spacing: 2px; background: transparent; border: none; outline: none;".format(self.accent_color))
        sidebar_layout.addWidget(self.brand_label)

        author_version_label = QLabel("By EriksW | 2.5.0", self.sidebar)
        author_version_label.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        author_version_label.setStyleSheet("""
            color: #718096;
            font-size: 11px;
            font-weight: 600;
            background: transparent;
            border: none;
        """)
        sidebar_layout.addWidget(author_version_label)
        sidebar_layout.addSpacing(10)

        self.menu_heading = QLabel(self.t("menu_title"), self.sidebar)
        self.menu_heading.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.menu_heading.setStyleSheet("color: #4a5568; font-weight: bold; font-size: 11px; letter-spacing: 1px; background: transparent; border: none;")
        sidebar_layout.addWidget(self.menu_heading)

        self.btn_home = QPushButton(self.t("menu_home"), self.sidebar)
        self.btn_mods = QPushButton(self.t("menu_mods"), self.sidebar)
        self.btn_settings = QPushButton(self.t("menu_settings"), self.sidebar)

        for btn in [self.btn_home, self.btn_mods, self.btn_settings]:
            btn.setCheckable(True)
            btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.btn_home.setChecked(True)

        sidebar_layout.addWidget(self.btn_home)
        sidebar_layout.addWidget(self.btn_mods)
        sidebar_layout.addWidget(self.btn_settings)

        sidebar_layout.addStretch()

        profile_capsule = QFrame(self.sidebar)
        profile_capsule.setStyleSheet("""
            QFrame {
                background-color: rgba(18, 26, 40, 0.85);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 12px;
            }
        """)
        capsule_layout = QHBoxLayout(profile_capsule)
        capsule_layout.setContentsMargins(10, 8, 12, 8)

        self.avatar = ClickableAvatar(self)
        self.update_avatar_style()
        if self.avatar_path:
            self.load_avatar_from_path(self.avatar_path)

        user_info = QVBoxLayout()
        user_info.setSpacing(0)
        self.nickname_label = QLabel(self.current_username, profile_capsule)
        self.nickname_label.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.nickname_label.setStyleSheet("color: #ffffff; font-weight: bold; font-size: 12px; background: transparent; border: none;")
        
        self.status_lbl = QLabel(self.t("ready"), profile_capsule)
        self.status_lbl.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.status_lbl.setStyleSheet("color: {0}; font-size: 10px; background: transparent; border: none;".format(self.accent_color))

        user_info.addWidget(self.nickname_label)
        user_info.addWidget(self.status_lbl)

        capsule_layout.addWidget(self.avatar)
        capsule_layout.addLayout(user_info)
        sidebar_layout.addWidget(profile_capsule)

        self.stacked_widget = QStackedWidget(self.particle_canvas)
        self.stacked_widget.setStyleSheet("background: transparent; border: none;")

        # --- Home Page ---
        home_page = QWidget()
        home_layout = QVBoxLayout(home_page)
        home_layout.setContentsMargins(10, 10, 10, 10)
        home_layout.setSpacing(14)

        dash_card = QFrame(home_page)
        dash_card.setStyleSheet("""
            QFrame {
                background-color: rgba(20, 30, 48, 0.65);
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 14px;
            }
        """)
        dash_layout = QVBoxLayout(dash_card)
        dash_layout.setContentsMargins(20, 16, 20, 16)

        self.dash_title = QLabel(self.t("dashboard"), dash_card)
        self.dash_title.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.dash_title.setStyleSheet("color: {0}; font-size: 12px; font-weight: bold; letter-spacing: 1px; background: transparent; border: none;".format(self.accent_color))

        self.welcome_title = QLabel("{0}, {1}".format(self.t("welcome"), self.current_username), dash_card)
        self.welcome_title.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.welcome_title.setStyleSheet("color: #ffffff; font-size: 22px; font-weight: bold; background: transparent; border: none;")

        dash_layout.addWidget(self.dash_title)
        dash_layout.addWidget(self.welcome_title)
        home_layout.addWidget(dash_card)

        console_card = QFrame(home_page)
        console_card.setStyleSheet("""
            QFrame {
                background-color: rgba(12, 18, 28, 0.78);
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 14px;
            }
        """)
        console_layout = QVBoxLayout(console_card)
        console_layout.setContentsMargins(16, 14, 16, 14)

        self.console_title_lbl = QLabel(self.t("system_console"), console_card)
        self.console_title_lbl.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.console_title_lbl.setStyleSheet("color: #718096; font-size: 11px; font-weight: bold; letter-spacing: 1px; background: transparent; border: none;")

        self.console_output = QTextEdit(console_card)
        self.console_output.setReadOnly(True)
        self.console_output.setStyleSheet("""
            QTextEdit {{
                background: transparent;
                color: {0};
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 12px;
                border: none;
            }}
        """.format(self.accent_color))

        console_layout.addWidget(self.console_title_lbl)
        console_layout.addWidget(self.console_output)
        home_layout.addWidget(console_card)

        controls_layout = QHBoxLayout()
        controls_layout.setSpacing(12)

        self.username_input = QLineEdit(home_page)
        self.username_input.setText(self.current_username)
        self.username_input.setPlaceholderText(self.t("username_placeholder"))
        self.username_input.setFixedHeight(48)
        self.username_input.setStyleSheet("""
            QLineEdit {{
                background-color: rgba(15, 23, 36, 0.8);
                color: #ffffff;
                border: 1px solid rgba(255, 255, 255, 0.12);
                border-radius: 10px;
                padding: 0 16px;
                font-size: 14px;
                font-weight: 600;
            }}
            QLineEdit:focus {{
                border: 1px solid {0};
            }}
        """.format(self.accent_color))
        self.username_input.textChanged.connect(self.update_username)

        self.offline_checkbox = QCheckBox(self.t("offline_mode_label"), home_page)
        self.offline_checkbox.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.offline_checkbox.setChecked(self.is_offline_mode)
        self.update_checkbox_style_main()
        self.offline_checkbox.stateChanged.connect(self.toggle_offline_mode)

        self.btn_action_login = QPushButton(self.t("ms_login_btn"), home_page)
        self.btn_action_login.setFixedHeight(48)
        self.btn_action_login.setFixedWidth(190)
        self.btn_action_login.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.update_ms_button_style()
        self.btn_action_login.clicked.connect(self.handle_login_action)

        self.btn_play = QPushButton(self.t("play_btn"), home_page)
        self.btn_play.setFixedHeight(48)
        self.btn_play.setFixedWidth(140)
        self.btn_play.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.update_play_button_style()
        self.btn_play.clicked.connect(self.start_launch_sequence)

        controls_layout.addWidget(self.username_input)
        controls_layout.addWidget(self.offline_checkbox)
        controls_layout.addWidget(self.btn_action_login)
        controls_layout.addWidget(self.btn_play)
        home_layout.addLayout(controls_layout)

        # --- Mods Page ---
        mods_page = QWidget()
        mods_layout = QVBoxLayout(mods_page)
        mods_layout.setContentsMargins(10, 10, 10, 10)
        mods_layout.setSpacing(14)
        mods_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        self.mods_label_widget = QLabel(self.t("mods_label"), mods_page)
        self.mods_label_widget.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.mods_label_widget.setStyleSheet("color: #ffffff; font-size: 20px; font-weight: bold; background: transparent; border: none;")
        mods_layout.addWidget(self.mods_label_widget)

        cards_row = QHBoxLayout()
        cards_row.setSpacing(16)
        cards_row.setAlignment(Qt.AlignmentFlag.AlignTop)

        visuals_col = QVBoxLayout()
        visuals_col.setSpacing(8)
        visuals_col.setAlignment(Qt.AlignmentFlag.AlignTop)

        self.btn_card_visuals = QPushButton(self.t("card_visuals_title"), mods_page)
        self.btn_card_visuals.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_card_visuals.setMinimumHeight(68)
        self.btn_card_visuals.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.btn_card_visuals.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.btn_card_visuals.clicked.connect(self.toggle_visuals_versions)
        visuals_col.addWidget(self.btn_card_visuals)

        self.visuals_versions_panel = QWidget(mods_page)
        self.visuals_versions_panel.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.visuals_versions_panel.setStyleSheet("background: transparent; border: none;")
        v_panel_layout = QHBoxLayout(self.visuals_versions_panel)
        v_panel_layout.setContentsMargins(0, 0, 0, 0)
        v_panel_layout.setSpacing(8)

        for ver in ["1.21.11", "1.21.4", "1.16.5"]:
            btn = QPushButton(ver, self.visuals_versions_panel)
            btn.setFixedHeight(42)
            btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            self.update_version_btn_style(btn, ver == self.selected_visual_version)
            btn.clicked.connect(lambda checked, v=ver: self.select_visual_version(v))
            v_panel_layout.addWidget(btn, 1)
            self.visual_version_btns.append((ver, btn))

        self.visuals_versions_panel.hide()
        visuals_col.addWidget(self.visuals_versions_panel)

        cheats_col = QVBoxLayout()
        cheats_col.setSpacing(8)
        cheats_col.setAlignment(Qt.AlignmentFlag.AlignTop)

        self.btn_card_cheats = QPushButton(self.t("card_cheats_title"), mods_page)
        self.btn_card_cheats.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_card_cheats.setMinimumHeight(68)
        self.btn_card_cheats.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.btn_card_cheats.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.btn_card_cheats.clicked.connect(self.toggle_cheats_versions)
        cheats_col.addWidget(self.btn_card_cheats)

        self.cheats_versions_panel = QWidget(mods_page)
        self.cheats_versions_panel.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.cheats_versions_panel.setStyleSheet("background: transparent; border: none;")
        c_panel_layout = QHBoxLayout(self.cheats_versions_panel)
        c_panel_layout.setContentsMargins(0, 0, 0, 0)
        c_panel_layout.setSpacing(8)

        for ver in ["1.21.11", "1.21.4", "1.16.5"]:
            btn = QPushButton(ver, self.cheats_versions_panel)
            btn.setFixedHeight(42)
            btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            self.update_version_btn_style(btn, ver == self.selected_cheat_version)
            btn.clicked.connect(lambda checked, v=ver: self.select_cheat_version(v))
            c_panel_layout.addWidget(btn, 1)
            self.cheat_version_btns.append((ver, btn))

        self.cheats_versions_panel.hide()
        cheats_col.addWidget(self.cheats_versions_panel)

        self.update_visuals_card_style()
        self.update_cheats_card_style()

        cards_row.addLayout(visuals_col, 1)
        cards_row.addLayout(cheats_col, 1)
        mods_layout.addLayout(cards_row)

        self.mod_menu_card = QFrame(mods_page)
        self.mod_menu_card.setStyleSheet("""
            QFrame {
                background-color: rgba(14, 21, 34, 0.85);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 14px;
            }
        """)
        mod_menu_layout = QVBoxLayout(self.mod_menu_card)
        mod_menu_layout.setContentsMargins(16, 14, 16, 14)
        mod_menu_layout.setSpacing(10)

        self.mod_menu_header = QLabel("", self.mod_menu_card)
        self.mod_menu_header.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.mod_menu_header.setStyleSheet("color: {0}; font-size: 13px; font-weight: bold; letter-spacing: 1px; background: transparent; border: none;".format(self.accent_color))
        mod_menu_layout.addWidget(self.mod_menu_header)

        mod_scroll = QScrollArea(self.mod_menu_card)
        mod_scroll.setWidgetResizable(True)
        mod_scroll.setFrameShape(QFrame.Shape.NoFrame)
        mod_scroll.setStyleSheet("""
            QScrollArea {
                background: transparent;
                border: none;
            }
            QScrollBar:vertical {
                background: rgba(255, 255, 255, 0.04);
                width: 6px;
                border-radius: 3px;
            }
            QScrollBar::handle:vertical {
                background: rgba(255, 255, 255, 0.2);
                border-radius: 3px;
            }
        """)

        self.mod_list_container = QWidget()
        self.mod_list_container.setStyleSheet("background: transparent;")
        self.mod_list_layout = QVBoxLayout(self.mod_list_container)
        self.mod_list_layout.setContentsMargins(0, 0, 4, 0)
        self.mod_list_layout.setSpacing(8)
        self.mod_list_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        mod_scroll.setWidget(self.mod_list_container)
        mod_menu_layout.addWidget(mod_scroll)

        self.mod_menu_card.hide()
        mods_layout.addWidget(self.mod_menu_card, 1)

        # --- Settings Page ---
        settings_page = QWidget()
        settings_layout = QVBoxLayout(settings_page)
        settings_layout.setContentsMargins(20, 20, 20, 20)
        settings_layout.setSpacing(15)

        self.settings_title = QLabel(self.t("settings_title"), settings_page)
        self.settings_title.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.settings_title.setStyleSheet("color: {0}; font-size: 14px; font-weight: bold; letter-spacing: 1px; background: transparent; border: none;".format(self.accent_color))

        visual_card = QFrame(settings_page)
        visual_card.setStyleSheet("""
            QFrame {
                background-color: rgba(20, 30, 48, 0.65);
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 14px;
            }
        """)
        visual_layout = QVBoxLayout(visual_card)
        visual_layout.setContentsMargins(20, 20, 20, 20)
        visual_layout.setSpacing(14)

        self.lang_heading = QLabel(self.t("lang_heading"), visual_card)
        self.lang_heading.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.lang_heading.setStyleSheet("color: #ffffff; font-size: 15px; font-weight: bold; background: transparent; border: none; outline: none;")

        self.lang_combo = QComboBox(visual_card)
        self.lang_combo.setFixedHeight(38)
        self.lang_combo.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.lang_combo.setStyleSheet(self.combo_box_stylesheet())
        self.lang_combo.addItem("English")
        self.lang_combo.addItem("Русский")
        self.lang_combo.setCurrentText(self.current_lang)
        self.lang_combo.currentIndexChanged.connect(self.change_language)

        self.visual_heading = QLabel(self.t("ui_color_heading"), visual_card)
        self.visual_heading.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.visual_heading.setStyleSheet("color: #ffffff; font-size: 15px; font-weight: bold; background: transparent; border: none; outline: none;")

        self.btn_pick_color = QPushButton(self.t("pick_color_btn"), visual_card)
        self.btn_pick_color.setFixedHeight(38)
        self.btn_pick_color.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.update_color_button_style()
        self.btn_pick_color.clicked.connect(self.open_color_dialog)

        self.snow_heading = QLabel(self.t("snow_heading"), visual_card)
        self.snow_heading.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.snow_heading.setStyleSheet("color: #ffffff; font-size: 15px; font-weight: bold; background: transparent; border: none; outline: none;")

        self.snow_checkbox = QCheckBox(self.t("snow_checkbox"), visual_card)
        self.snow_checkbox.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.snow_checkbox.setChecked(self.snow_enabled)
        self.update_checkbox_style()
        self.snow_checkbox.stateChanged.connect(self.toggle_snow)

        visual_layout.addWidget(self.lang_heading)
        visual_layout.addWidget(self.lang_combo)
        visual_layout.addSpacing(6)
        visual_layout.addWidget(self.visual_heading)
        visual_layout.addWidget(self.btn_pick_color)
        visual_layout.addSpacing(6)
        visual_layout.addWidget(self.snow_heading)
        visual_layout.addWidget(self.snow_checkbox)

        settings_layout.addWidget(self.settings_title)
        settings_layout.addWidget(visual_card)
        settings_layout.addStretch()

        # --- Loading Screen Page ---
        loading_page = QWidget()
        loading_layout = QVBoxLayout(loading_page)
        loading_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        loading_layout.setSpacing(20)

        loading_card = QFrame(loading_page)
        loading_card.setFixedSize(420, 220)
        loading_card.setStyleSheet("""
            QFrame {
                background-color: rgba(14, 20, 32, 0.85);
                border: 1px solid rgba(0, 230, 118, 0.4);
                border-radius: 16px;
            }
        """)
        card_layout = QVBoxLayout(loading_card)
        card_layout.setContentsMargins(30, 30, 30, 30)
        card_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.loading_title_lbl = QLabel("LAUNCHING GAME", loading_card)
        self.loading_title_lbl.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.loading_title_lbl.setStyleSheet("color: {0}; font-size: 14px; font-weight: 900; letter-spacing: 2px; background: transparent; border: none;".format(self.accent_color))
        self.loading_title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.loading_status_label = QLabel(self.t("checking_mods"), loading_card)
        self.loading_status_label.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.loading_status_label.setStyleSheet("color: #ffffff; font-size: 13px; font-weight: 600; background: transparent; border: none;")
        self.loading_status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.progress_bar = QProgressBar(loading_card)
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setFixedHeight(12)
        self.update_progress_bar_style()

        card_layout.addWidget(self.loading_title_lbl)
        card_layout.addSpacing(10)
        card_layout.addWidget(self.loading_status_label)
        card_layout.addSpacing(15)
        card_layout.addWidget(self.progress_bar)

        loading_layout.addWidget(loading_card)

        self.stacked_widget.addWidget(home_page)
        self.stacked_widget.addWidget(mods_page)
        self.stacked_widget.addWidget(settings_page)
        self.stacked_widget.addWidget(loading_page)

        self.btn_home.clicked.connect(lambda: self.switch_page(0, self.btn_home, "Home"))
        self.btn_mods.clicked.connect(lambda: self.switch_page(1, self.btn_mods, "Visuals & Cheats"))
        self.btn_settings.clicked.connect(lambda: self.switch_page(2, self.btn_settings, "Settings"))

        body_layout.addWidget(self.sidebar)
        body_layout.addWidget(self.stacked_widget)
        canvas_layout.addLayout(body_layout)

        self.update_sidebar_style()

        self.log_message(self.t("init_msg"))
        self.log_message(self.t("ready_msg"))

        self.snow_timer = QTimer(self)
        self.snow_timer.timeout.connect(self.particle_canvas.update_snow)
        self.snow_timer.start(30)

        enable_windows_blur(self)

    def toggle_offline_mode(self, state):
        self.is_offline_mode = (state == Qt.CheckState.Checked.value)
        if self.is_offline_mode:
            self.log_message(self.t("offline_selected"))
        else:
            self.log_message(self.t("online_selected"))
        self.save_config()

    def handle_login_action(self):
        if self.is_offline_mode:
            offline_id = generate_offline_uuid(self.current_username)
            self.log_message(f"Offline account ready | User: {self.current_username} | UUID: {offline_id[:8]}...")
        else:
            self.log_message(self.t("ms_login_prompt"))
            ms_url = "https://login.live.com/oauth20_authorize.srf?client_id=00000000441cc96b&redirect_uri=https://login.live.com/oauth20_desktop.srf&response_type=code&scope=service::user.auth.xboxlive.com::MBI_SSL"
            QDesktopServices.openUrl(QUrl(ms_url))

    def toggle_visuals_versions(self):
        is_visible = self.visuals_versions_panel.isVisible()
        self.visuals_versions_panel.setVisible(not is_visible)
        if not is_visible:
            self.cheats_versions_panel.hide()
            self.open_mod_menu("visuals", self.selected_visual_version)
        self.update_visuals_card_style()
        self.update_cheats_card_style()

    def select_visual_version(self, version):
        self.selected_visual_version = version
        for ver, btn in self.visual_version_btns:
            self.update_version_btn_style(btn, ver == self.selected_visual_version)
        self.update_visuals_card_style()
        self.open_mod_menu("visuals", version)
        self.log_message(f"Visuals version set to: {self.selected_visual_version}")
        self.save_config()

    def toggle_cheats_versions(self):
        is_visible = self.cheats_versions_panel.isVisible()
        self.cheats_versions_panel.setVisible(not is_visible)
        if not is_visible:
            self.visuals_versions_panel.hide()
            self.open_mod_menu("cheats", self.selected_cheat_version)
        self.update_cheats_card_style()
        self.update_visuals_card_style()

    def select_cheat_version(self, version):
        self.selected_cheat_version = version
        for ver, btn in self.cheat_version_btns:
            self.update_version_btn_style(btn, ver == self.selected_cheat_version)
        self.update_cheats_card_style()
        self.open_mod_menu("cheats", version)
        self.log_message(f"Cheats version set to: {self.selected_cheat_version}")
        self.save_config()

    def open_mod_menu(self, category, version):
        self.active_mod_category = category
        cat_label = self.t("card_visuals_title") if category == "visuals" else self.t("card_cheats_title")
        self.mod_menu_header.setText(f"{cat_label.upper()} MODS — {version}")
        self.mod_menu_header.setStyleSheet("color: {0}; font-size: 13px; font-weight: bold; letter-spacing: 1px; background: transparent; border: none;".format(self.accent_color))

        while self.mod_list_layout.count():
            item = self.mod_list_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

        self.mod_checkboxes = []
        mods = MOD_CATALOG.get(category, {}).get(version, [])
        active_ids = self.enabled_mods.setdefault(category, {}).setdefault(version, [])

        for mod in mods:
            row_frame = QFrame(self.mod_list_container)
            row_frame.setFixedHeight(52)
            row_frame.setStyleSheet("""
                QFrame {
                    background-color: rgba(22, 33, 52, 0.85);
                    border: 1px solid rgba(255, 255, 255, 0.1);
                    border-radius: 10px;
                }
            """)
            row_layout = QHBoxLayout(row_frame)
            row_layout.setContentsMargins(14, 6, 14, 6)
            row_layout.setSpacing(12)

            text_col = QVBoxLayout()
            text_col.setSpacing(1)

            name_lbl = QLabel(mod["name"], row_frame)
            name_lbl.setStyleSheet("color: #ffffff; font-size: 13px; font-weight: bold; background: transparent; border: none;")

            desc_lbl = QLabel(mod["desc"], row_frame)
            desc_lbl.setStyleSheet("color: #94a3b8; font-size: 11px; background: transparent; border: none;")

            text_col.addWidget(name_lbl)
            text_col.addWidget(desc_lbl)

            chk = QCheckBox(row_frame)
            chk.setCursor(Qt.CursorShape.PointingHandCursor)
            chk.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            chk.setChecked(mod["id"] in active_ids)
            chk.setStyleSheet("""
                QCheckBox {{
                    background: transparent;
                    outline: none;
                }}
                QCheckBox::indicator {{
                    width: 20px;
                    height: 20px;
                    border-radius: 6px;
                    border: 1.5px solid rgba(255, 255, 255, 0.25);
                    background-color: rgba(12, 18, 28, 0.9);
                }}
                QCheckBox::indicator:hover {{
                    border: 1.5px solid {0};
                }}
                QCheckBox::indicator:checked {{
                    background-color: {0};
                    border: 1.5px solid {0};
                }}
            """.format(self.accent_color))
            chk.stateChanged.connect(lambda state, c=category, v=version, m=mod: self.toggle_mod_item(c, v, m, state == Qt.CheckState.Checked.value))

            row_layout.addLayout(text_col, 1)
            row_layout.addWidget(chk)

            self.mod_list_layout.addWidget(row_frame)
            self.mod_checkboxes.append(chk)

        self.mod_menu_card.show()

    def toggle_mod_item(self, category, version, mod, enabled):
        active_ids = self.enabled_mods.setdefault(category, {}).setdefault(version, [])
        if enabled and mod["id"] not in active_ids:
            active_ids.append(mod["id"])
            self.log_message(f"Enabled {mod['name']} ({version})")
        elif not enabled and mod["id"] in active_ids:
            active_ids.remove(mod["id"])
            self.log_message(f"Disabled {mod['name']} ({version})")
        self.save_config()

    def update_visuals_card_style(self):
        is_open = self.visuals_versions_panel.isVisible() if self.visuals_versions_panel else False
        if is_open:
            self.btn_card_visuals.setStyleSheet("""
                QPushButton {{
                    background-color: rgba(22, 33, 52, 0.92);
                    color: #ffffff;
                    font-size: 16px;
                    font-weight: bold;
                    border: 1.5px solid {0};
                    border-radius: 12px;
                    text-align: center;
                    outline: none;
                }}
            """.format(self.accent_color))
        else:
            self.btn_card_visuals.setStyleSheet("""
                QPushButton {{
                    background-color: rgba(20, 30, 48, 0.72);
                    color: #ffffff;
                    font-size: 16px;
                    font-weight: bold;
                    border: 1px solid rgba(255, 255, 255, 0.12);
                    border-radius: 12px;
                    text-align: center;
                    outline: none;
                }}
                QPushButton:hover {{
                    border: 1px solid {0}99;
                    background-color: rgba(25, 38, 60, 0.88);
                }}
            """.format(self.accent_color))

    def update_cheats_card_style(self):
        is_open = self.cheats_versions_panel.isVisible() if self.cheats_versions_panel else False
        if is_open:
            self.btn_card_cheats.setStyleSheet("""
                QPushButton {{
                    background-color: rgba(22, 33, 52, 0.92);
                    color: #ffffff;
                    font-size: 16px;
                    font-weight: bold;
                    border: 1.5px solid {0};
                    border-radius: 12px;
                    text-align: center;
                    outline: none;
                }}
            """.format(self.accent_color))
        else:
            self.btn_card_cheats.setStyleSheet("""
                QPushButton {{
                    background-color: rgba(20, 30, 48, 0.72);
                    color: #ffffff;
                    font-size: 16px;
                    font-weight: bold;
                    border: 1px solid rgba(255, 255, 255, 0.12);
                    border-radius: 12px;
                    text-align: center;
                    outline: none;
                }}
                QPushButton:hover {{
                    border: 1px solid {0}99;
                    background-color: rgba(25, 38, 60, 0.88);
                }}
            """.format(self.accent_color))

    def update_version_btn_style(self, btn, is_selected):
        if is_selected:
            btn.setStyleSheet("""
                QPushButton {{
                    background-color: {0}2b;
                    color: {0};
                    border: 1.5px solid {0};
                    border-radius: 10px;
                    font-weight: bold;
                    font-size: 13px;
                    text-align: center;
                    outline: none;
                }}
            """.format(self.accent_color))
        else:
            btn.setStyleSheet("""
                QPushButton {{
                    background-color: rgba(22, 33, 52, 0.88);
                    color: #e2e8f0;
                    border: 1px solid rgba(255, 255, 255, 0.14);
                    border-radius: 10px;
                    font-weight: 600;
                    font-size: 13px;
                    text-align: center;
                    outline: none;
                }}
                QPushButton:hover {{
                    background-color: rgba(30, 45, 70, 0.95);
                    border: 1px solid {0}88;
                    color: #ffffff;
                }}
            """.format(self.accent_color))

    def t(self, key):
        lang_dict = LOCALIZATIONS.get(self.current_lang, LOCALIZATIONS["English"])
        return lang_dict.get(key, key)

    def combo_box_stylesheet(self):
        return """
            QComboBox {
                background-color: rgba(15, 23, 36, 0.7);
                color: #ffffff;
                border: 1px solid rgba(255, 255, 255, 0.15);
                border-radius: 8px;
                padding: 0 12px;
                font-size: 13px;
                font-weight: 600;
                outline: none;
            }
            QComboBox:focus {
                border: 1px solid rgba(255, 255, 255, 0.25);
            }
            QComboBox::drop-down {
                border: 0px;
            }
            QComboBox QAbstractItemView {
                background-color: #0f1724;
                color: #ffffff;
                selection-background-color: rgba(0, 230, 118, 0.2);
                border: 1px solid rgba(255, 255, 255, 0.1);
                outline: none;
            }
        """

    def update_color_button_style(self):
        self.btn_pick_color.setStyleSheet("""
            QPushButton {{
                background-color: rgba(15, 23, 36, 0.7);
                color: #ffffff;
                border: 1px solid rgba(255, 255, 255, 0.15);
                border-radius: 8px;
                padding: 0 12px;
                font-size: 13px;
                font-weight: 600;
                outline: none;
            }}
            QPushButton:hover {{
                border: 1px solid {0};
                background-color: rgba(20, 30, 48, 0.9);
            }}
        """.format(self.accent_color))

    def update_ms_button_style(self):
        self.btn_action_login.setStyleSheet("""
            QPushButton {{
                background-color: rgba(0, 120, 212, 0.85);
                color: #ffffff;
                font-weight: bold;
                font-size: 13px;
                border: none;
                border-radius: 10px;
                outline: none;
            }}
            QPushButton:hover {{
                background-color: rgba(0, 120, 212, 1.0);
            }}
            QPushButton:pressed {{
                background-color: rgba(0, 90, 160, 1.0);
            }}
        """)

    def update_checkbox_style(self):
        self.snow_checkbox.setStyleSheet("""
            QCheckBox {{
                color: #cbd5e0;
                font-size: 13px;
                font-weight: 600;
                background: transparent;
                spacing: 10px;
                outline: none;
            }}
            QCheckBox::indicator {{
                width: 18px;
                height: 18px;
                border-radius: 5px;
                border: 1px solid rgba(255, 255, 255, 0.2);
                background-color: rgba(15, 23, 36, 0.7);
            }}
            QCheckBox::indicator:hover {{
                border: 1px solid {0};
            }}
            QCheckBox::indicator:checked {{
                background-color: {0};
                border: 1px solid {0};
            }}
        """.format(self.accent_color))

    def update_checkbox_style_main(self):
        self.offline_checkbox.setStyleSheet("""
            QCheckBox {{
                color: #cbd5e0;
                font-size: 12px;
                font-weight: 600;
                background: transparent;
                spacing: 6px;
                outline: none;
            }}
            QCheckBox::indicator {{
                width: 16px;
                height: 16px;
                border-radius: 4px;
                border: 1px solid rgba(255, 255, 255, 0.2);
                background-color: rgba(15, 23, 36, 0.7);
            }}
            QCheckBox::indicator:hover {{
                border: 1px solid {0};
            }}
            QCheckBox::indicator:checked {{
                background-color: {0};
                border: 1px solid {0};
            }}
        """.format(self.accent_color))

    def toggle_snow(self, state):
        self.snow_enabled = (state == Qt.CheckState.Checked.value)
        self.particle_canvas.set_snow_enabled(self.snow_enabled)
        self.save_config()

    def open_color_dialog(self):
        initial_color = QColor(self.accent_color)
        color = QColorDialog.getColor(initial_color, self, "Select Accent Color")
        if color.isValid():
            new_hex = color.name()
            self.apply_new_accent_color(new_hex)

    def apply_new_accent_color(self, hex_color):
        self.accent_color = hex_color
        
        self.brand_label.setStyleSheet("color: {0}; font-size: 20px; font-weight: 900; letter-spacing: 2px; background: transparent; border: none; outline: none;".format(self.accent_color))
        self.status_lbl.setStyleSheet("color: {0}; font-size: 10px; background: transparent; border: none;".format(self.accent_color))
        self.dash_title.setStyleSheet("color: {0}; font-size: 12px; font-weight: bold; letter-spacing: 1px; background: transparent; border: none;".format(self.accent_color))
        self.console_output.setStyleSheet("""
            QTextEdit {{
                background: transparent;
                color: {0};
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 12px;
                border: none;
            }}
        """.format(self.accent_color))
        self.username_input.setStyleSheet("""
            QLineEdit {{
                background-color: rgba(15, 23, 36, 0.8);
                color: #ffffff;
                border: 1px solid rgba(255, 255, 255, 0.12);
                border-radius: 10px;
                padding: 0 16px;
                font-size: 14px;
                font-weight: 600;
            }}
            QLineEdit:focus {{
                border: 1px solid {0};
            }}
        """.format(self.accent_color))
        self.loading_title_lbl.setStyleSheet("color: {0}; font-size: 14px; font-weight: 900; letter-spacing: 2px; background: transparent; border: none;".format(self.accent_color))
        self.settings_title.setStyleSheet("color: {0}; font-size: 14px; font-weight: bold; letter-spacing: 1px; background: transparent; border: none;".format(self.accent_color))
        
        self.update_visuals_card_style()
        self.update_cheats_card_style()
        for ver, btn in self.visual_version_btns:
            self.update_version_btn_style(btn, ver == self.selected_visual_version)
        for ver, btn in self.cheat_version_btns:
            self.update_version_btn_style(btn, ver == self.selected_cheat_version)

        if self.mod_menu_card and self.mod_menu_card.isVisible():
            ver = self.selected_visual_version if self.active_mod_category == "visuals" else self.selected_cheat_version
            self.open_mod_menu(self.active_mod_category, ver)
        
        self.update_sidebar_style()
        self.update_play_button_style()
        self.update_progress_bar_style()
        self.update_avatar_style()
        self.update_color_button_style()
        self.update_checkbox_style()
        self.update_checkbox_style_main()
        
        self.save_config()
        self.log_message("{0} {1}.".format(self.t("color_changed"), self.accent_color))

    def load_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.current_username = data.get("username", "Player")
                    self.avatar_path = data.get("avatar_path", "")
                    self.accent_color = data.get("accent_color", "#00E676")
                    self.current_lang = data.get("language", "English")
                    self.snow_enabled = data.get("snow_enabled", False)
                    self.is_offline_mode = data.get("is_offline_mode", True)
                    self.selected_visual_version = data.get("selected_visual_version", "1.21.4")
                    self.selected_cheat_version = data.get("selected_cheat_version", "1.21.4")
                    saved_mods = data.get("enabled_mods")
                    if isinstance(saved_mods, dict):
                        self.enabled_mods = saved_mods
            except Exception as e:
                print(f"Error loading config: {e}")

    def save_config(self):
        data = {
            "username": self.current_username,
            "avatar_path": self.avatar_path,
            "accent_color": self.accent_color,
            "language": self.current_lang,
            "snow_enabled": self.snow_enabled,
            "is_offline_mode": self.is_offline_mode,
            "selected_visual_version": self.selected_visual_version,
            "selected_cheat_version": self.selected_cheat_version,
            "enabled_mods": self.enabled_mods
        }
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
        except Exception as e:
            print(f"Error saving config: {e}")

    def update_sidebar_style(self):
        self.sidebar.setStyleSheet("""
            QFrame {{
                background-color: rgba(15, 23, 36, 0.78);
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 14px;
            }}
            QPushButton {{
                color: #a0aec0;
                background-color: transparent;
                border: none;
                border-radius: 10px;
                padding: 12px 14px;
                font-size: 14px;
                font-weight: 600;
                text-align: left;
                outline: none;
            }}
            QPushButton:hover {{
                color: #ffffff;
                background-color: rgba(255, 255, 255, 0.06);
            }}
            QPushButton:checked {{
                color: #ffffff;
                background-color: rgba(255, 255, 255, 0.09);
                border: 1px solid {0}55;
            }}
        """.format(self.accent_color))

    def update_play_button_style(self):
        self.btn_play.setStyleSheet("""
            QPushButton {{
                background-color: {0};
                color: #000000;
                font-weight: 900;
                font-size: 16px;
                letter-spacing: 1px;
                border: none;
                border-radius: 10px;
                outline: none;
            }}
            QPushButton:hover {{
                background-color: #ffffff;
            }}
            QPushButton:pressed {{
                background-color: #cccccc;
            }}
        """.format(self.accent_color))

    def update_progress_bar_style(self):
        self.progress_bar.setStyleSheet("""
            QProgressBar {{
                background-color: rgba(0, 0, 0, 0.4);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 6px;
                text-align: center;
            }}
            QProgressBar::chunk {{
                background-color: {0};
                border-radius: 5px;
            }}
        """.format(self.accent_color))

    def update_avatar_style(self):
        self.avatar.setStyleSheet("""
            QLabel {{
                color: {0}; 
                font-size: 20px; 
                background-color: rgba(0, 0, 0, 0.4); 
                border: 1px solid {0}66;
                border-radius: 24px; 
            }}
        """.format(self.accent_color))

    def change_language(self, index):
        self.current_lang = self.lang_combo.currentText()
        
        self.menu_heading.setText(self.t("menu_title"))
        self.btn_home.setText(self.t("menu_home"))
        self.btn_mods.setText(self.t("menu_mods"))
        self.btn_settings.setText(self.t("menu_settings"))
        self.dash_title.setText(self.t("dashboard"))
        self.welcome_title.setText("{0}, {1}".format(self.t("welcome"), self.current_username))
        self.console_title_lbl.setText(self.t("system_console"))
        self.username_input.setPlaceholderText(self.t("username_placeholder"))
        self.offline_checkbox.setText(self.t("offline_mode_label"))
        self.btn_action_login.setText(self.t("ms_login_btn"))
        self.btn_play.setText(self.t("play_btn"))
        self.status_lbl.setText(self.t("ready"))
        self.mods_label_widget.setText(self.t("mods_label"))
        self.btn_card_visuals.setText(self.t("card_visuals_title"))
        self.btn_card_cheats.setText(self.t("card_cheats_title"))
        self.settings_title.setText(self.t("settings_title"))
        self.lang_heading.setText(self.t("lang_heading"))
        self.visual_heading.setText(self.t("ui_color_heading"))
        self.btn_pick_color.setText(self.t("pick_color_btn"))
        self.snow_heading.setText(self.t("snow_heading"))
        self.snow_checkbox.setText(self.t("snow_checkbox"))

        if self.mod_menu_card and self.mod_menu_card.isVisible():
            ver = self.selected_visual_version if self.active_mod_category == "visuals" else self.selected_cheat_version
            self.open_mod_menu(self.active_mod_category, ver)
        
        self.save_config()
        self.log_message(self.t("lang_changed"))

    def load_avatar_from_path(self, path):
        if os.path.exists(path):
            pixmap = QPixmap(path)
            if not pixmap.isNull():
                scaled_pixmap = pixmap.scaled(
                    48, 48, 
                    Qt.AspectRatioMode.KeepAspectRatioByExpanding, 
                    Qt.TransformationMode.SmoothTransformation
                )
                rounded_pixmap = QPixmap(48, 48)
                rounded_pixmap.fill(Qt.GlobalColor.transparent)
                
                painter = QPainter(rounded_pixmap)
                painter.setRenderHint(QPainter.RenderHint.Antialiasing)
                
                path_clip = QPainterPath()
                path_clip.addEllipse(0, 0, 48, 48)
                painter.setClipPath(path_clip)
                painter.drawPixmap(0, 0, scaled_pixmap)
                painter.end()

                self.avatar.setPixmap(rounded_pixmap)
                self.avatar.setText("")

    def change_avatar_image(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Profile Avatar", "", "Image Files (*.png *.jpg *.jpeg *.bmp)"
        )
        if file_path:
            self.avatar_path = file_path
            self.load_avatar_from_path(file_path)
            self.save_config()
            self.log_message(self.t("avatar_updated"))

    def log_message(self, message):
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        formatted_log = "<span style='color: #718096;'>[{0}]</span> <span style='color: {1};'>[INFO]</span> <span style='color: #cbd5e0;'>{2}</span>".format(timestamp, self.accent_color, message)
        self.console_output.append(formatted_log)
        
        scrollbar = self.console_output.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def update_username(self, text):
        name = text.strip() or "Player"
        self.current_username = name
        self.nickname_label.setText(name)
        self.welcome_title.setText("{0}, {1}".format(self.t("welcome"), name))
        self.save_config()

    def switch_page(self, index, active_btn, page_name):
        self.stacked_widget.setCurrentIndex(index)
        for btn in [self.btn_home, self.btn_mods, self.btn_settings]:
            btn.setChecked(btn == active_btn)

    def start_launch_sequence(self):
        if self.launch_thread and self.launch_thread.isRunning():
            return

        target_version = self.selected_visual_version if self.active_mod_category == "visuals" else self.selected_cheat_version
        clean_name = self.username_input.text().strip() or "Player"
        self.current_username = clean_name

        self.btn_play.setEnabled(False)
        self.username_input.setEnabled(False)
        self.status_lbl.setText(self.t("launching"))
        self.status_lbl.setStyleSheet("color: #ff9800; font-size: 10px; background: transparent; border: none;")

        self.log_message(f"{self.t('launch_seq')} {self.current_username} | Version: {target_version}")
        self.stacked_widget.setCurrentIndex(3)
        self.loading_status_label.setText(self.t("verifying_mods"))
        self.progress_bar.setValue(0)

        self.launch_thread = MinecraftLaunchThread(target_version, self.current_username, self.is_offline_mode)
        self.launch_thread.status_signal.connect(self.loading_status_label.setText)
        self.launch_thread.log_signal.connect(self.log_message)
        self.launch_thread.progress_signal.connect(self.progress_bar.setValue)
        self.launch_thread.finished_signal.connect(self.on_minecraft_launch_finished)
        self.launch_thread.start()

    def on_minecraft_launch_finished(self, success, message):
        self.log_message(message)
        self.loading_status_label.setText(message)
        QTimer.singleShot(900, self.finish_launch)

    def finish_launch(self):
        self.stacked_widget.setCurrentIndex(0)
        self.btn_play.setEnabled(True)
        self.username_input.setEnabled(True)
        self.status_lbl.setText(self.t("ready"))
        self.status_lbl.setStyleSheet("color: {0}; font-size: 10px; background: transparent; border: none;".format(self.accent_color))

    def closeEvent(self, event):
        self.save_config()
        event.accept()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.old_pos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if self.old_pos is not None:
            delta = event.globalPosition().toPoint() - self.old_pos
            self.move(self.x() + delta.x(), self.y() + delta.y())
            self.old_pos = event.globalPosition().toPoint()

    def mouseReleaseEvent(self, event):
        self.old_pos = None

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = FrizikLauncher()
    window.show()
    sys.exit(app.exec())