"""
settings_ui.py — PyQt6 Settings Dashboard for Tamil Transliterator.
Premium dark mode design with custom toggle switches and a testing sandbox.
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QComboBox, QLineEdit, QFrame, QTabWidget,
    QTableWidget, QTableWidgetItem, QPushButton,
    QHeaderView, QMessageBox, QDialog, QScrollArea
)
from PyQt6.QtGui import QPainter, QColor, QBrush, QFont, QCloseEvent
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve, pyqtProperty, pyqtSlot
import keyboard_hook
import config_manager

# ──────────────────────────────────────────────
# Custom Animated Toggle Switch (Pill Style)
# ──────────────────────────────────────────────
class ToggleSwitch(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setCheckable(True)
        self.setFixedSize(64, 26)
        self._checked = False
        self._handle_position = 3.0
        
        self._animation = QPropertyAnimation(self, b"handle_position", self)
        self._animation.setDuration(150)
        self._animation.setEasingCurve(QEasingCurve.Type.InOutQuad)

    def isChecked(self) -> bool:
        return self._checked

    def setChecked(self, checked: bool):
        if self._checked == checked:
            return
        self._checked = checked
        self._animate_toggle()

    def setCheckable(self, checkable: bool):
        pass

    def _animate_toggle(self):
        start = self._handle_position
        end = 41.0 if self._checked else 3.0
        self._animation.stop()
        self._animation.setStartValue(start)
        self._animation.setEndValue(end)
        self._animation.start()

    @pyqtProperty(float)
    def handle_position(self) -> float:
        return self._handle_position

    @handle_position.setter
    def handle_position(self, pos: float):
        self._handle_position = pos
        self.update()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._checked = not self._checked
            self._animate_toggle()
            self.clicked.emit(self._checked)
            
    class ClickedSignal:
        def __init__(self):
            self._handlers = []
        def connect(self, handler):
            self._handlers.append(handler)
        def emit(self, val):
            for h in self._handlers:
                h(val)

    clicked = ClickedSignal()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Track
        track_color = QColor("#3498db") if self._checked else QColor("#cbd5e1")
        painter.setBrush(QBrush(track_color))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(0, 0, self.width(), self.height(), 13, 13)
        
        # Text
        painter.setPen(QColor("#ffffff") if self._checked else QColor("#64748b"))
        font = painter.font()
        font.setBold(True)
        font.setPointSize(9)
        painter.setFont(font)
        
        if self._checked:
            painter.drawText(10, 0, 30, self.height(), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, "ON")
        else:
            painter.drawText(24, 0, 30, self.height(), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, "OFF")

        # Thumb
        painter.setBrush(QBrush(QColor("#ffffff")))
        painter.drawEllipse(int(self._handle_position), 3, 20, 20)
        painter.end()


# ──────────────────────────────────────────────
# Key Mappings Viewer Dialog
# ──────────────────────────────────────────────
class KeyMappingsDialog(QDialog):
    def __init__(self, language="Tamil", parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Current {language} Key Mappings")
        self.setFixedSize(350, 500)
        # Inherit styles
        if parent:
            self.setStyleSheet(parent.styleSheet())
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        
        lbl = QLabel(f"Active {language} Keyboard Mappings")
        lbl.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 10px;")
        layout.addWidget(lbl)
        
        table = QTableWidget()
        table.setColumnCount(2)
        table.setHorizontalHeaderLabels(["English Key", f"{language} Character"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        
        all_mappings = []
        if language.lower() == "hindi":
            from languages.hindi import mapping as hindi_mapping
            for k, v in hindi_mapping.VOWELS.items():
                all_mappings.append((k, v))
            for k, v in hindi_mapping.VOWEL_SIGNS.items():
                all_mappings.append((k, v))
            for k, v in hindi_mapping.CONSONANTS.items():
                all_mappings.append((k, v))
            for k, v in hindi_mapping.CONJUNCTS.items():
                all_mappings.append((k, v))
        else:
            from languages.tamil import mapping as tamil_mapping
            for k, v in tamil_mapping.VOWELS.items():
                all_mappings.append((k, v))
            for k, v in tamil_mapping.AYTHAM.items():
                all_mappings.append((k, v))
            for k, v in tamil_mapping.CONSONANTS.items():
                all_mappings.append((k, v))
            for k, v in tamil_mapping.GRANTHA.items():
                all_mappings.append((k, v))
            for k, v in tamil_mapping.VOWEL_SIGNS.items():
                all_mappings.append((k, v))
                
            # Add standalone string variables like ka, kaa, ki, ...
            for name, val in vars(tamil_mapping).items():
                if isinstance(val, str) and not name.startswith('__') and name != 'PULLI':
                    all_mappings.append((name, val))
            
            
        table.setRowCount(len(all_mappings))
        for row, (k, v) in enumerate(all_mappings):
            i1 = QTableWidgetItem(k)
            i1.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            i2 = QTableWidgetItem(v)
            i2.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            table.setItem(row, 0, i1)
            table.setItem(row, 1, i2)
            
        layout.addWidget(table)


# ──────────────────────────────────────────────
# Settings Window Widget
# ──────────────────────────────────────────────
class TransliteratorSettingsWindow(QWidget):
    def __init__(self, bridge, tray_icon=None, parent=None):
        super().__init__(parent)
        self.bridge = bridge
        self.tray_icon = tray_icon
        self.should_close_to_tray = True
        
        # Load configuration and custom mappings
        self.config = config_manager.load_config()
        self.custom_mappings = config_manager.load_custom_mappings()
        
        # Initialize runtime mappings in engine
        from languages.tamil import mapping as tamil_mapping
        tamil_mapping.initialize_runtime_mappings(self.custom_mappings)
        
        # Apply hotkey configuration to hook on launch
        keyboard_hook._state['hotkey'] = self.config.get('hotkey', 'f12')
        keyboard_hook.set_state_active(self.config.get('active_on_startup', False))

        
        self.init_ui()
        self._populate_table()
        
        # Connect bridge notifications to update UI state
        self.bridge.state_changed.connect(self.on_ime_state_changed)

    def init_ui(self):
        self.setWindowTitle("Tamil Transliterator  —  Settings")
        self.setFixedSize(580, 820)
        
        # Main Layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(14)
        
        # Set Object Name for styling the main window specifically
        self.setObjectName("TransliteratorSettingsWindow")
        
        # Stylesheet
        self.setStyleSheet("""
            #TransliteratorSettingsWindow {
                background-color: #f4f7fb;
            }
            QWidget {
                color: #2c3e50;
                font-family: 'Segoe UI', sans-serif;
                font-size: 14px;
            }
            QLabel {
                background: transparent;
            }
            QFrame#card {
                background-color: #ffffff;
                border: 1px solid #dce4ec;
                border-radius: 12px;
            }
            QLabel#title {
                font-size: 24px;
                font-weight: bold;
                color: #2c3e50;
            }
            QLabel#subtitle {
                font-size: 13px;
                color: #7f8c8d;
            }
            QLabel#label-bold {
                font-weight: bold;
                color: #2c3e50;
            }
            QLabel#label-desc {
                font-size: 12px;
                color: #5d6d7e;
            }
            QLabel#status-badge {
                font-size: 13px;
                font-weight: bold;
                border-radius: 6px;
            }
            QComboBox {
                background-color: #ffffff;
                border: 1px solid #dce4ec;
                border-radius: 6px;
                padding: 6px 12px;
                color: #2c3e50;
                min-width: 100px;
            }
            QComboBox:hover {
                border-color: #3498db;
            }
            QComboBox QAbstractItemView {
                background-color: #ffffff;
                border: 1px solid #dce4ec;
                selection-background-color: #3498db;
                selection-color: #ffffff;
            }
            QLineEdit {
                background-color: #f9fbfd;
                border: 1px solid #dce4ec;
                border-radius: 8px;
                padding: 12px 16px;
                font-size: 14px;
                color: #2c3e50;
            }
            QLineEdit:focus {
                border-color: #3498db;
                background-color: #ffffff;
            }
            QTabWidget::pane {
                border: 1px solid #dce4ec;
                border-radius: 12px;
                background-color: #ffffff;
                padding: 8px;
            }
            QTabBar::tab {
                background-color: #e8ecf1;
                border: 1px solid #dce4ec;
                border-bottom: none;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                padding: 8px 20px;
                color: #5d6d7e;
                font-weight: bold;
                font-size: 13px;
            }
            QTabBar::tab:selected {
                background-color: #ffffff;
                border-color: #dce4ec;
                border-bottom-color: #ffffff;
                color: #3498db;
            }
            QTableWidget {
                background-color: #ffffff;
                border: 1px solid #dce4ec;
                border-radius: 8px;
                color: #2c3e50;
                gridline-color: #e2e8f0;
            }
            QHeaderView::section {
                background-color: #f8fafc;
                color: #5d6d7e;
                border: 1px solid #dce4ec;
                border-bottom: 2px solid #dce4ec;
                font-weight: bold;
                padding: 8px;
            }
            QScrollBar:vertical {
                border: none;
                background: #f1f5f9;
                width: 10px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background: #cbd5e1;
                min-height: 20px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical:hover {
                background: #94a3b8;
            }
        """)

        # 1. HEADER SECTION
        header_layout = QHBoxLayout()
        logo_label = QLabel("த")
        logo_label.setFixedSize(46, 46)
        logo_label.setStyleSheet("""
            background-color: #3498db;
            border-radius: 10px;
            color: white;
            font-size: 26px;
            font-weight: bold;
            qproperty-alignment: 'AlignCenter';
        """)
        
        title_vbox = QVBoxLayout()
        title_label = QLabel("Transliterator")
        title_label.setObjectName("title")
        subtitle_label = QLabel("System-Wide Tamil Keyboard")
        subtitle_label.setObjectName("subtitle")
        title_vbox.addWidget(title_label)
        title_vbox.addWidget(subtitle_label)
        title_vbox.setSpacing(2)
        
        # Status Badge
        self.status_badge = QLabel("English Mode")
        self.status_badge.setObjectName("status-badge")
        self.status_badge.setFixedSize(110, 26)
        self.status_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.update_status_badge(keyboard_hook._state['active'])

        header_layout.addWidget(logo_label)
        header_layout.addLayout(title_vbox)
        header_layout.addStretch()
        header_layout.addWidget(self.status_badge)
        layout.addLayout(header_layout)

        # Create Tab Widget
        self.tab_widget = QTabWidget()
        
        # ────────── TAB 1: GENERAL SETTINGS ──────────
        general_tab = QWidget()
        general_tab_layout = QVBoxLayout(general_tab)
        general_tab_layout.setContentsMargins(0, 0, 0, 0)
        
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        scroll_area.setStyleSheet("QScrollArea { background-color: transparent; }")
        
        scroll_content = QWidget()
        general_layout = QVBoxLayout(scroll_content)
        general_layout.setContentsMargins(4, 4, 4, 4)
        general_layout.setSpacing(12)
        
        scroll_area.setWidget(scroll_content)
        general_tab_layout.addWidget(scroll_area)

        # Settings Card
        settings_card = QFrame()
        settings_card.setObjectName("card")
        settings_layout = QVBoxLayout(settings_card)
        settings_layout.setContentsMargins(18, 14, 18, 14)
        settings_layout.setSpacing(12)

        # Row 1: Enable Keyboard Active
        row1 = QHBoxLayout()
        r1_lbl_v = QVBoxLayout()
        r1_title = QLabel("Transliterator Active")
        r1_title.setObjectName("label-bold")
        r1_desc = QLabel("Enable or disable transliteration typing globally")
        r1_desc.setObjectName("label-desc")
        r1_lbl_v.addWidget(r1_title)
        r1_lbl_v.addWidget(r1_desc)
        self.tamil_switch = ToggleSwitch()
        self.tamil_switch.setChecked(keyboard_hook._state['active'])
        self.tamil_switch.clicked.connect(self._on_tamil_toggle)
        row1.addLayout(r1_lbl_v)
        row1.addStretch()
        row1.addWidget(self.tamil_switch)
        settings_layout.addLayout(row1)

        # Divider
        settings_layout.addWidget(self._create_divider())

        # Row 2: Activation Hotkey
        row2 = QHBoxLayout()
        r2_lbl_v = QVBoxLayout()
        r2_title = QLabel("Toggle Hotkey")
        r2_title.setObjectName("label-bold")
        r2_desc = QLabel("Key used to toggle Transliterator mode on and off")
        r2_desc.setObjectName("label-desc")
        r2_lbl_v.addWidget(r2_title)
        r2_lbl_v.addWidget(r2_desc)
        
        self.hotkey_combo = QComboBox()
        self.hotkey_combo.addItems(["F12", "F11", "F10", "F9", "F8", "F7", "Ctrl+Space", "Alt+Space", "Ctrl+Shift+T"])
        current_hotkey = self.config.get("toggle_key", "F8")
        self.hotkey_combo.setCurrentText(current_hotkey if current_hotkey in [self.hotkey_combo.itemText(i) for i in range(self.hotkey_combo.count())] else "F8")
        self.hotkey_combo.currentTextChanged.connect(self._on_hotkey_changed)
        
        row2.addLayout(r2_lbl_v)
        row2.addStretch()
        row2.addWidget(self.hotkey_combo)
        settings_layout.addLayout(row2)

        # Divider
        settings_layout.addWidget(self._create_divider())

        # Row 2.5: Language Selection
        row2_5 = QHBoxLayout()
        r2_5_lbl_v = QVBoxLayout()
        r2_5_title = QLabel("Language")
        r2_5_title.setObjectName("label-bold")
        r2_5_desc = QLabel("Select the target language for transliteration")
        r2_5_desc.setObjectName("label-desc")
        r2_5_lbl_v.addWidget(r2_5_title)
        r2_5_lbl_v.addWidget(r2_5_desc)
        
        self.lang_combo = QComboBox()
        self.lang_combo.addItems(["Tamil", "Hindi"])
        self.lang_combo.setCurrentText(self.config.get("language", "Tamil"))
        self.lang_combo.currentTextChanged.connect(self._on_lang_changed)
        
        row2_5.addLayout(r2_5_lbl_v)
        row2_5.addStretch()
        row2_5.addWidget(self.lang_combo)
        settings_layout.addLayout(row2_5)

        # Divider
        settings_layout.addWidget(self._create_divider())

        # Row 3: Active on Startup
        row3 = QHBoxLayout()
        r3_lbl_v = QVBoxLayout()
        r3_title = QLabel("Active on Startup")
        r3_title.setObjectName("label-bold")
        r3_desc = QLabel("Enable Tamil typing mode automatically on app start")
        r3_desc.setObjectName("label-desc")
        r3_lbl_v.addWidget(r3_title)
        r3_lbl_v.addWidget(r3_desc)
        self.startup_active_switch = ToggleSwitch()
        self.startup_active_switch.setChecked(self.config.get("active_on_startup", False))
        self.startup_active_switch.clicked.connect(self._on_startup_active_toggle)
        row3.addLayout(r3_lbl_v)
        row3.addStretch()
        row3.addWidget(self.startup_active_switch)
        settings_layout.addLayout(row3)

        # Divider
        settings_layout.addWidget(self._create_divider())

        # Row 4: Start with Windows
        row4 = QHBoxLayout()
        r4_lbl_v = QVBoxLayout()
        r4_title = QLabel("Start with Windows")
        r4_title.setObjectName("label-bold")
        r4_desc = QLabel("Launch the IME automatically when Windows boots")
        r4_desc.setObjectName("label-desc")
        r4_lbl_v.addWidget(r4_title)
        r4_lbl_v.addWidget(r4_desc)
        self.startup_switch = ToggleSwitch()
        self.startup_switch.setChecked(self.config.get("start_with_windows", False))
        self.startup_switch.clicked.connect(self._on_startup_toggle)
        row4.addLayout(r4_lbl_v)
        row4.addStretch()
        row4.addWidget(self.startup_switch)
        settings_layout.addLayout(row4)
        # Divider
        settings_layout.addWidget(self._create_divider())

        # Row 5: Smart Typing
        row5 = QHBoxLayout()
        r5_lbl_v = QVBoxLayout()
        r5_title = QLabel("Smart Typing")
        r5_title.setObjectName("label-bold")
        r5_desc = QLabel("Enable context-aware 'n' resolution (e.g., nth -> ந்த, nd -> ண்ட)")
        r5_desc.setObjectName("label-desc")
        r5_lbl_v.addWidget(r5_title)
        r5_lbl_v.addWidget(r5_desc)
        self.smart_switch = ToggleSwitch()
        self.smart_switch.setChecked(self.config.get("smart_typing", True))
        self.smart_switch.clicked.connect(self._on_smart_typing_toggle)
        row5.addLayout(r5_lbl_v)
        row5.addStretch()
        row5.addWidget(self.smart_switch)
        settings_layout.addLayout(row5)
        # Divider
        settings_layout.addWidget(self._create_divider())

        # Row 7: Clear History
        row6 = QHBoxLayout()
        r6_lbl_v = QVBoxLayout()
        r6_title = QLabel("Clear Typing Memory")
        r6_title.setObjectName("label-bold")
        r6_desc = QLabel("Erase your typing history database and reset completions")
        r6_desc.setObjectName("label-desc")
        r6_lbl_v.addWidget(r6_title)
        r6_lbl_v.addWidget(r6_desc)
        
        self.clear_btn = QPushButton("Clear History")
        self.clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 6px 14px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        self.clear_btn.clicked.connect(self._on_clear_history)
        
        row6.addLayout(r6_lbl_v)
        row6.addStretch()
        row6.addWidget(self.clear_btn)
        settings_layout.addLayout(row6)

        # Divider
        settings_layout.addWidget(self._create_divider())

        # Row 8: View Key Mappings
        row8 = QHBoxLayout()
        r8_lbl_v = QVBoxLayout()
        r8_title = QLabel("View Key Mappings")
        r8_title.setObjectName("label-bold")
        r8_desc = QLabel("Check the currently active keyboard mapping rules")
        r8_desc.setObjectName("label-desc")
        r8_lbl_v.addWidget(r8_title)
        r8_lbl_v.addWidget(r8_desc)
        
        self.view_mappings_btn = QPushButton("View Mappings")
        self.view_mappings_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 6px 14px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        self.view_mappings_btn.clicked.connect(self._on_view_mappings)
        row8.addLayout(r8_lbl_v)
        row8.addStretch()
        row8.addWidget(self.view_mappings_btn)
        settings_layout.addLayout(row8)

        # Divider
        settings_layout.addWidget(self._create_divider())

        # Row 9: Custom Key Mappings
        row9 = QHBoxLayout()
        r9_lbl_v = QVBoxLayout()
        r9_title = QLabel("Custom Key Mappings")
        r9_title.setObjectName("label-bold")
        r9_desc = QLabel("Create and manage your own custom phonetic key mappings")
        r9_desc.setObjectName("label-desc")
        r9_lbl_v.addWidget(r9_title)
        r9_lbl_v.addWidget(r9_desc)
        
        self.custom_mappings_btn = QPushButton("Manage Mappings")
        self.custom_mappings_btn.setStyleSheet("""
            QPushButton {
                background-color: #2ecc71;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 6px 14px;
                font-weight: bold;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
        """)
        self.custom_mappings_btn.clicked.connect(self._on_custom_mappings)
        row9.addLayout(r9_lbl_v)
        row9.addStretch()
        row9.addWidget(self.custom_mappings_btn)
        settings_layout.addLayout(row9)

        general_layout.addWidget(settings_card)


        # Quick Testing Card
        test_card = QFrame()
        test_card.setObjectName("card")
        test_layout = QVBoxLayout(test_card)
        test_layout.setContentsMargins(18, 12, 18, 12)
        test_layout.setSpacing(6)
        
        test_title = QLabel("Quick Sandbox Typing Area")
        test_title.setObjectName("label-bold")
        test_layout.addWidget(test_title)
        
        self.test_input = QLineEdit()
        self.test_input.setPlaceholderText("Type Tanglish here to test (e.g. vanakkam, epdi, saptiya)...")
        test_layout.addWidget(self.test_input)
        general_layout.addWidget(test_card)

        # Cheat Sheet Card
        cheat_card = QFrame()
        cheat_card.setObjectName("card")
        cheat_layout = QVBoxLayout(cheat_card)
        cheat_layout.setContentsMargins(18, 10, 18, 10)
        cheat_layout.setSpacing(4)
        
        cheat_title = QLabel("Transliterator Convention Highlights:")
        cheat_title.setObjectName("label-bold")
        cheat_title.setStyleSheet("font-size: 11px; color: #a0aec0;")
        cheat_layout.addWidget(cheat_title)
        
        cheat_text = QLabel("ee ➔ ஏ (NOT ஈ)  |  oo ➔ ஓ (NOT ஊ)  |  w ➔ ந (NOT வ)  |  S ➔ ஸ\nn ➔ ன  |  G ➔ ங  |  J ➔ ஞ  |  R ➔ ற  |  N ➔ ண  |  L ➔ ள", self)
        cheat_text.setStyleSheet("font-size: 12px; color: #5d6d7e; line-height: 1.4; font-weight: bold;")
        cheat_layout.addWidget(cheat_text)
        general_layout.addWidget(cheat_card)
        
        self.tab_widget.addTab(general_tab, "General Settings")

        # ────────── TAB 2: CUSTOM SHORTCUTS ──────────
        shortcuts_tab = QWidget()
        shortcuts_layout = QVBoxLayout(shortcuts_tab)
        shortcuts_layout.setContentsMargins(4, 4, 4, 4)
        shortcuts_layout.setSpacing(12)

        desc = QLabel("Customize your word-level overrides (e.g., replace 'nandri' with 'நன்றி' instantly).")
        desc.setObjectName("label-desc")
        desc.setWordWrap(True)
        shortcuts_layout.addWidget(desc)

        # Table Widget
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Tanglish Shortcut", "Tamil Text", "Action"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        shortcuts_layout.addWidget(self.table)

        # Add Entry Form Card
        add_card = QFrame()
        add_card.setObjectName("card")
        add_layout = QHBoxLayout(add_card)
        add_layout.setContentsMargins(12, 10, 12, 10)
        add_layout.setSpacing(8)

        self.tanglish_input = QLineEdit()
        self.tanglish_input.setPlaceholderText("Tanglish (e.g. nandri)")
        self.tanglish_input.setStyleSheet("padding: 8px 12px; font-size: 13px;")

        self.tamil_output = QLineEdit()
        self.tamil_output.setPlaceholderText("Tamil (e.g. நன்றி)")
        self.tamil_output.setStyleSheet("padding: 8px 12px; font-size: 13px;")

        add_btn = QPushButton("Add")
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 18px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        add_btn.clicked.connect(self._add_custom_mapping)

        add_layout.addWidget(self.tanglish_input)
        add_layout.addWidget(self.tamil_output)
        add_layout.addWidget(add_btn)
        shortcuts_layout.addWidget(add_card)

        self.tab_widget.addTab(shortcuts_tab, "Custom Words")
        layout.addWidget(self.tab_widget)

    def _populate_table(self):
        self.table.setRowCount(0)
        for row_idx, (tanglish, tamil) in enumerate(sorted(self.custom_mappings.items())):
            self.table.insertRow(row_idx)
            
            item_tanglish = QTableWidgetItem(tanglish)
            item_tanglish.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row_idx, 0, item_tanglish)
            
            item_tamil = QTableWidgetItem(tamil)
            item_tamil.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row_idx, 1, item_tamil)
            
            delete_btn = QPushButton("Delete")
            delete_btn.setObjectName("delete-btn")
            delete_btn.setFixedSize(65, 24)
            delete_btn.setStyleSheet("""
                QPushButton {
                    background-color: #e74c3c;
                    color: white;
                    border: none;
                    border-radius: 4px;
                    font-size: 12px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #c0392b;
                }
            """)
            delete_btn.clicked.connect(lambda checked, k=tanglish: self._delete_custom_mapping(k))
            self.table.setCellWidget(row_idx, 2, delete_btn)

    def _add_custom_mapping(self):
        tanglish = self.tanglish_input.text().strip().lower()
        tamil = self.tamil_output.text().strip()
        
        if not tanglish or not tamil:
            QMessageBox.warning(self, "Validation Error", "Both Tanglish and Tamil fields must be filled!")
            return
            
        if ' ' in tanglish:
            QMessageBox.warning(self, "Validation Error", "Tanglish shortcut must be a single word (no spaces)!")
            return
            
        self.custom_mappings[tanglish] = tamil
        config_manager.save_custom_mappings(self.custom_mappings)
        
        from languages.tamil import mapping as tamil_mapping
        tamil_mapping.initialize_runtime_mappings(self.custom_mappings)
        
        self._populate_table()
        self.tanglish_input.clear()
        self.tamil_output.clear()
        print(f"[Mappings] Added custom shortcut: {tanglish} -> {tamil}", flush=True)

    def _delete_custom_mapping(self, key: str):
        if key in self.custom_mappings:
            del self.custom_mappings[key]
            config_manager.save_custom_mappings(self.custom_mappings)
            
            from languages.tamil import mapping as tamil_mapping
            tamil_mapping.initialize_runtime_mappings(self.custom_mappings)
            
            self._populate_table()
            print(f"[Mappings] Deleted custom shortcut: {key}", flush=True)

    def _create_divider(self) -> QFrame:
        div = QFrame()
        div.setFrameShape(QFrame.Shape.HLine)
        div.setFrameShadow(QFrame.Shadow.Sunken)
        div.setStyleSheet("background-color: #e2e8f0; max-height: 1px; border: none;")
        return div

    def update_status_badge(self, active: bool):
        lang = self.config.get("language", "Tamil")
        if active:
            self.status_badge.setText(f"{lang} Active")
            self.status_badge.setStyleSheet("background-color: #3498db; color: white; border-radius: 6px; padding: 4px;")
        else:
            self.status_badge.setText("English Mode")
            self.status_badge.setStyleSheet("background-color: #94a3b8; color: white; border-radius: 6px; padding: 4px;")

    @pyqtSlot(bool)
    def on_ime_state_changed(self, active: bool):
        """Update Settings UI elements when state is updated from hotkey/tray icon."""
        self.tamil_switch.setChecked(active)
        self.update_status_badge(active)

    def _on_tamil_toggle(self, checked: bool):
        keyboard_hook.set_state_active(checked)

    def _on_hotkey_changed(self, hotkey: str):
        self.config["toggle_key"] = hotkey
        config_manager.save_config(self.config)
        keyboard_hook._state['hotkey'] = hotkey.lower()
        print(f"[Config] Hotkey updated to: {hotkey}", flush=True)

    def _on_lang_changed(self, lang: str):
        self.config["language"] = lang
        config_manager.save_config(self.config)
        keyboard_hook._state['language'] = lang
        self.update_status_badge(keyboard_hook._state['active'])
        print(f"[Config] Language updated to: {lang}", flush=True)

    def _on_startup_active_toggle(self, checked: bool):
        self.config["active_on_startup"] = checked
        config_manager.save_config(self.config)

    def _on_startup_toggle(self, checked: bool):
        success = config_manager.set_startup(checked)
        if success:
            self.config["start_with_windows"] = checked
            config_manager.save_config(self.config)
        else:
            self.startup_switch.setChecked(not checked)

    def _on_smart_typing_toggle(self, checked: bool):
        self.config["smart_typing"] = checked
        config_manager.save_config(self.config)
        from languages.tamil import rules as transliterator
        transliterator.set_smart_typing(checked)

    def _on_clear_history(self):
        reply = QMessageBox.question(
            self, 
            "Clear Typing Memory", 
            "Are you sure you want to clear your typing memory history?\nThis will erase all learned words and reset to defaults.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            import typing_memory
            success = typing_memory.clear_history()
            if success:
                QMessageBox.information(self, "Success", "Typing memory history cleared successfully!")
            else:
                QMessageBox.warning(self, "Error", "Failed to clear typing memory history.")

    def _on_view_mappings(self):
        lang = self.config.get("language", "Tamil")
        dlg = KeyMappingsDialog(language=lang, parent=self)
        dlg.exec()

    def _on_custom_mappings(self):
        from custom_key_mapping_ui import CustomKeyMappingWindow
        if not hasattr(self, '_custom_mapping_window') or self._custom_mapping_window is None:
            self._custom_mapping_window = CustomKeyMappingWindow(parent=None)
        self._custom_mapping_window.show()
        self._custom_mapping_window.raise_()
        self._custom_mapping_window.activateWindow()
        self._custom_mapping_window._load_table()


    def closeEvent(self, event: QCloseEvent):
        """Override close event to minimize to tray instead of exiting the app."""
        if self.should_close_to_tray:
            event.ignore()
            self.hide()
            if self.tray_icon:
                self.tray_icon.showMessage(
                    "Tamil Transliterator",
                    "The application is still running in the system tray.",
                    self.tray_icon.MessageIcon.Information,
                    2000
                )
        else:
            event.accept()
