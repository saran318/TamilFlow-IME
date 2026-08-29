"""
tray_app.py — PyQt6 System Tray implementation for Azhagi Tamil IME.
Dynamic icon rendering with custom state bridge.
"""

from PyQt6.QtWidgets import QSystemTrayIcon, QMenu
from PyQt6.QtGui import QIcon, QPixmap, QPainter, QColor, QFont, QLinearGradient, QBrush, QAction
from PyQt6.QtCore import QObject, pyqtSignal, pyqtSlot, Qt
import keyboard_hook

class StateBridge(QObject):
    """Thread-safe bridge to propagate IME state changes to the Qt UI thread."""
    state_changed = pyqtSignal(bool)

class TransliteratorTrayApp(QSystemTrayIcon):
    def __init__(self, bridge: StateBridge, exit_callback, parent=None):
        super().__init__(parent)
        self.bridge = bridge
        self.exit_callback = exit_callback
        self.settings_window = None  # Will be set by main
        
        # Connect the state change signal from the bridge
        self.bridge.state_changed.connect(self.on_state_changed)
        
        # Setup context menu
        self.menu = QMenu()
        
        # 1. Title/Header (disabled)
        self.title_action = QAction("Tamil Transliterator", self)
        self.title_action.setEnabled(False)
        self.menu.addAction(self.title_action)
        self.menu.addSeparator()
        
        # 2. Settings action
        self.settings_action = QAction("Settings...", self)
        self.settings_action.triggered.connect(self._on_show_settings)
        self.menu.addAction(self.settings_action)
        
        # 3. Mode Toggle (Checkable)
        self.toggle_action = QAction("Transliterator Mode", self)
        self.toggle_action.setCheckable(True)
        self.toggle_action.triggered.connect(self._on_menu_toggle)
        self.menu.addAction(self.toggle_action)
        
        # Add Custom Word
        self.add_word_action = QAction("Add Custom Word...", self)
        self.add_word_action.triggered.connect(self._on_add_word)
        self.menu.addAction(self.add_word_action)

        # Custom Key Mappings
        self.custom_mappings_action = QAction("Custom Key Mappings...", self)
        self.custom_mappings_action.triggered.connect(self._on_custom_mappings)
        self.menu.addAction(self.custom_mappings_action)
        self._custom_mapping_window = None
        
        # 4. Exit action
        self.menu.addSeparator()
        self.exit_action = QAction("Exit", self)
        self.exit_action.triggered.connect(self._on_exit)
        self.menu.addAction(self.exit_action)
        
        self.setContextMenu(self.menu)
        self.setToolTip("Tamil Transliterator")
        
        # Listen to clicking/triggering the tray icon directly
        self.activated.connect(self._on_activated)
        
        # Initialize UI with current state
        self.on_state_changed(keyboard_hook._state['active'])

    def _generate_icon(self, text: str, is_active: bool) -> QIcon:
        """Dynamically render a premium high-res icon in memory using QPainter."""
        size = 64
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.GlobalColor.transparent)
        
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        
        # Gradient background
        gradient = QLinearGradient(0, 0, 0, size)
        if is_active:
            gradient.setColorAt(0.0, QColor("#2ecc71"))  # Emerald light
            gradient.setColorAt(1.0, QColor("#27ae60"))  # Emerald dark
        else:
            gradient.setColorAt(0.0, QColor("#bdc3c7"))  # Light gray
            gradient.setColorAt(1.0, QColor("#7f8c8d"))  # Slate gray
            
        painter.setBrush(QBrush(gradient))
        painter.setPen(Qt.PenStyle.NoPen)
        
        # Squircle (radius 14)
        painter.drawRoundedRect(2, 2, size - 4, size - 4, 14, 14)
        
        # Draw white text
        painter.setPen(QColor("white"))
        font = QFont("Segoe UI", 26, QFont.Weight.Bold)
        painter.setFont(font)
        
        painter.drawText(0, 0, size, size, Qt.AlignmentFlag.AlignCenter, text)
        painter.end()
        
        return QIcon(pixmap)

    @pyqtSlot(bool)
    def on_state_changed(self, active: bool):
        """Update the icon and checkmark state when IME state changes."""
        hotkey_str = keyboard_hook._state.get('hotkey', 'f8').upper()
        lang = keyboard_hook._state.get('language', 'Tamil')
        self.toggle_action.setText(f"{lang} Mode ({hotkey_str})")
        self.title_action.setText(f"{lang} Transliterator")
        
        if active:
            icon_char = "अ" if lang == "Hindi" else "த"
            self.setIcon(self._generate_icon(icon_char, True))
            self.toggle_action.setChecked(True)
        else:
            self.setIcon(self._generate_icon("A", False))
            self.toggle_action.setChecked(False)

    def _on_menu_toggle(self, checked: bool):
        """Called when user clicks the checkable menu option."""
        keyboard_hook.set_state_active(checked)

    def _on_show_settings(self):
        """Show and bring the Settings window to the front."""
        if self.settings_window:
            self.settings_window.show()
            self.settings_window.raise_()
            self.settings_window.activateWindow()

    def _on_activated(self, reason):
        """Toggle mode on click; open settings on double click."""
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            current_state = keyboard_hook._state['active']
            keyboard_hook.set_state_active(not current_state)
        elif reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self._on_show_settings()

    def _on_exit(self):
        """Call exit callback to shut down the app cleanly."""
        self.exit_callback()

    def _on_add_word(self):
        from PyQt6.QtWidgets import QInputDialog
        word, ok = QInputDialog.getText(None, "Add to Dictionary", "Enter a Tamil/Hindi word to add to the custom dictionary:")
        if ok and word:
            import spell_checker
            spell_checker.add_words_to_dictionary([word.strip()], persist=True)

    def _on_custom_mappings(self):
        from custom_key_mapping_ui import CustomKeyMappingWindow
        if self._custom_mapping_window is None:
            self._custom_mapping_window = CustomKeyMappingWindow(parent=None)
        self._custom_mapping_window.show()
        self._custom_mapping_window.raise_()
        self._custom_mapping_window.activateWindow()
        self._custom_mapping_window._load_table()
