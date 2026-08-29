"""
custom_key_mapping_ui.py — Dedicated UI window for Custom Key Mapping Manager.

Completely standalone PyQt6 dialog. No dependency on any language module.
Can be launched from the tray menu or settings window.
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QTableWidget, QTableWidgetItem, QPushButton,
    QHeaderView, QMessageBox, QLineEdit, QComboBox,
    QDialogButtonBox, QAbstractItemView, QFileDialog,
    QFrame, QSizePolicy
)
from PyQt6.QtGui import QFont, QColor, QBrush, QIcon
from PyQt6.QtCore import Qt, QSize
import custom_key_mapping_manager as mgr

# ─────────────────────────────────────────────────────────────
# Style constants — matches the app's dark theme
# ─────────────────────────────────────────────────────────────
_STYLE = """
QDialog, QWidget {
    background-color: #1a1a2e;
    color: #e8e8f0;
    font-family: 'Segoe UI', sans-serif;
    font-size: 13px;
}
QLabel#title {
    font-size: 20px;
    font-weight: bold;
    color: #a78bfa;
    padding: 8px 0px 4px 0px;
}
QLabel#subtitle {
    font-size: 12px;
    color: #888;
    padding-bottom: 10px;
}
QTableWidget {
    background-color: #16213e;
    border: 1px solid #2d2d5e;
    border-radius: 8px;
    gridline-color: #2d2d5e;
    color: #e8e8f0;
    font-size: 13px;
    selection-background-color: #6d28d9;
}
QTableWidget::item {
    padding: 8px 12px;
    border: none;
}
QHeaderView::section {
    background-color: #0f3460;
    color: #a78bfa;
    font-weight: bold;
    font-size: 12px;
    padding: 8px;
    border: none;
    border-bottom: 2px solid #6d28d9;
}
QPushButton {
    background-color: #6d28d9;
    color: white;
    border: none;
    border-radius: 6px;
    padding: 8px 16px;
    font-weight: bold;
    font-size: 12px;
    min-height: 32px;
}
QPushButton:hover {
    background-color: #7c3aed;
}
QPushButton:pressed {
    background-color: #4c1d95;
}
QPushButton#deleteBtn {
    background-color: #991b1b;
}
QPushButton#deleteBtn:hover {
    background-color: #b91c1c;
}
QPushButton#deleteBtn:pressed {
    background-color: #7f1d1d;
}
QPushButton#closeBtn {
    background-color: #4b5563;
}
QPushButton#closeBtn:hover {
    background-color: #4b5563;
}
QLineEdit, QComboBox {
    background-color: #16213e;
    border: 1px solid #2d2d5e;
    border-radius: 6px;
    padding: 6px 10px;
    color: #e8e8f0;
}
QLineEdit:focus, QComboBox:focus {
    border: 1px solid #7c3aed;
}
"""

class AddEditMappingDialog(QDialog):
    """Small dialog to add or edit a key mapping."""
    def __init__(self, parent=None, language: str = "Tamil", key: str = "", output: str = "", is_edit: bool = False):
        super().__init__(parent)
        self.setWindowTitle("Edit Custom Mapping" if is_edit else "Add Custom Mapping")
        self.setFixedSize(360, 240)
        self.setStyleSheet(_STYLE)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Language selection
        layout.addWidget(QLabel("Language:"))
        self.lang_combo = QComboBox()
        self.lang_combo.addItems(["Tamil", "Hindi"])
        self.lang_combo.setCurrentText(language.capitalize())
        if is_edit:
            self.lang_combo.setEnabled(False) # Keep language read-only during edit
        layout.addWidget(self.lang_combo)
        
        # Key input
        layout.addWidget(QLabel("English Key (e.g. 'ko', 'zz', 'ri'):"))
        self.key_edit = QLineEdit()
        self.key_edit.setText(key)
        layout.addWidget(self.key_edit)
        
        # Mapped value input
        layout.addWidget(QLabel("Unicode Output (e.g. 'கோ', 'ழ்', 'ऋ'):"))
        self.output_edit = QLineEdit()
        self.output_edit.setText(output)
        layout.addWidget(self.output_edit)
        
        layout.addSpacing(10)
        
        # Action buttons
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
    def get_data(self):
        return (
            self.lang_combo.currentText(),
            self.key_edit.text().strip(),
            self.output_edit.text().strip()
        )


class CustomKeyMappingWindow(QDialog):
    """Main window for managing custom key mappings."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Settings — Custom Key Mappings")
        self.setMinimumSize(700, 500)
        self.resize(750, 520)
        self.setStyleSheet(_STYLE)
        
        # Main horizontal layout
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)
        
        # Left Panel (Title, Subtitle, Table, Status Label)
        left_panel = QVBoxLayout()
        
        title = QLabel("Custom Key Mappings")
        title.setObjectName("title")
        left_panel.addWidget(title)
        
        subtitle = QLabel("Create and manage your own English to Tamil/Hindi transliteration key overrides.")
        subtitle.setObjectName("subtitle")
        left_panel.addWidget(subtitle)
        
        # Mappings Table
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Language", "English Key", "Mapped Output", "Status"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.doubleClicked.connect(self.on_edit)
        left_panel.addWidget(self.table)
        
        # Status message label
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: #a78bfa; font-weight: bold;")
        left_panel.addWidget(self.status_label)
        
        main_layout.addLayout(left_panel, 3)
        
        # Right Panel (Buttons)
        right_panel = QVBoxLayout()
        right_panel.addSpacing(40) # Spacer below title level
        
        add_btn = QPushButton("Add New Mapping")
        add_btn.clicked.connect(self.on_add)
        right_panel.addWidget(add_btn)
        
        edit_btn = QPushButton("Edit Selection")
        edit_btn.clicked.connect(self.on_edit)
        right_panel.addWidget(edit_btn)
        
        del_btn = QPushButton("Delete Selection")
        del_btn.setObjectName("deleteBtn")
        del_btn.clicked.connect(self.on_delete)
        right_panel.addWidget(del_btn)
        
        # Divider Line
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFrameShadow(QFrame.Shadow.Sunken)
        line.setStyleSheet("background-color: #2d2d5e; max-height: 1px;")
        right_panel.addWidget(line)
        
        import_btn = QPushButton("Import JSON")
        import_btn.clicked.connect(self.on_import)
        right_panel.addWidget(import_btn)
        
        export_btn = QPushButton("Export JSON")
        export_btn.clicked.connect(self.on_export)
        right_panel.addWidget(export_btn)
        
        right_panel.addStretch()
        
        close_btn = QPushButton("Close")
        close_btn.setObjectName("closeBtn")
        close_btn.clicked.connect(self.accept)
        right_panel.addWidget(close_btn)
        
        main_layout.addLayout(right_panel, 1)
        
        # Load and populate data
        self._load_table()

    def _load_table(self):
        """Reload all custom key mappings from memory into the QTableWidget."""
        rows = mgr.get_all_mappings()
        self.table.setRowCount(len(rows))
        
        for idx, row in enumerate(rows):
            lang_item = QTableWidgetItem(row["language"])
            lang_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            key_item = QTableWidgetItem(row["key"])
            key_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            out_item = QTableWidgetItem(row["output"])
            out_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            status_item = QTableWidgetItem("Active")
            status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            status_item.setForeground(QBrush(QColor("#34d399"))) # Nice active green
            
            self.table.setItem(idx, 0, lang_item)
            self.table.setItem(idx, 1, key_item)
            self.table.setItem(idx, 2, out_item)
            self.table.setItem(idx, 3, status_item)

    def on_add(self):
        """Open Add Dialog and add a new mapping."""
        dlg = AddEditMappingDialog(self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            lang, key, out = dlg.get_data()
            if not key or not out:
                QMessageBox.warning(self, "Invalid Inputs", "Both Key and Output text must be filled.")
                return
            
            success, msg = mgr.add_mapping(lang, key, out)
            if success:
                self._load_table()
                self.flash_status(f"Added mapping '{key}' -> '{out}' successfully.")
            else:
                QMessageBox.critical(self, "Failed to Add", msg)

    def on_edit(self):
        """Open Edit Dialog for the selected mapping."""
        selected_row = self.table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "No Selection", "Please select a key mapping to edit.")
            return
            
        lang = self.table.item(selected_row, 0).text()
        old_key = self.table.item(selected_row, 1).text()
        old_out = self.table.item(selected_row, 2).text()
        
        dlg = AddEditMappingDialog(self, language=lang, key=old_key, output=old_out, is_edit=True)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            _, new_key, new_out = dlg.get_data()
            if not new_key or not new_out:
                QMessageBox.warning(self, "Invalid Inputs", "Both Key and Output text must be filled.")
                return
                
            success, msg = mgr.update_mapping(lang, old_key, new_key, new_out)
            if success:
                self._load_table()
                self.flash_status(f"Updated mapping successfully.")
            else:
                QMessageBox.critical(self, "Failed to Update", msg)

    def on_delete(self):
        """Delete the selected key mapping."""
        selected_row = self.table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "No Selection", "Please select a key mapping to delete.")
            return
            
        lang = self.table.item(selected_row, 0).text()
        key = self.table.item(selected_row, 1).text()
        
        confirm = QMessageBox.question(
            self, "Confirm Delete",
            f"Are you sure you want to delete the custom mapping for '{key}' in {lang}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if confirm == QMessageBox.StandardButton.Yes:
            if mgr.delete_mapping(lang, key):
                self._load_table()
                self.flash_status(f"Deleted custom mapping for '{key}'.")
            else:
                QMessageBox.critical(self, "Failed to Delete", "Could not delete key mapping.")

    def on_import(self):
        """Import mappings from a JSON file."""
        filepath, _ = QFileDialog.getOpenFileName(
            self, "Import Custom Mappings", "", "JSON Files (*.json)"
        )
        if not filepath:
            return
            
        reply = QMessageBox.question(
            self, "Import Conflict Options",
            "Do you want to OVERWRITE existing custom mapping keys with imported values?\n\n"
            "Yes = Overwrite existing keys\n"
            "No = Skip duplicates and import new keys only",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        overwrite = (reply == QMessageBox.StandardButton.Yes)
        
        success, msg, count = mgr.import_from_file(filepath, overwrite=overwrite)
        if success:
            self._load_table()
            self.flash_status(msg)
            QMessageBox.information(self, "Import Successful", msg)
        else:
            QMessageBox.critical(self, "Import Failed", msg)

    def on_export(self):
        """Export all mappings to a JSON file."""
        filepath, _ = QFileDialog.getSaveFileName(
            self, "Export Custom Mappings", "custom_key_mappings.json", "JSON Files (*.json)"
        )
        if not filepath:
            return
            
        success, msg = mgr.export_to_file(filepath)
        if success:
            self.flash_status(msg)
            QMessageBox.information(self, "Export Successful", msg)
        else:
            QMessageBox.critical(self, "Export Failed", msg)

    def flash_status(self, message: str):
        """Show message on status label, then fade it out after 4 seconds."""
        self.status_label.setText(message)
        from PyQt6.QtCore import QTimer
        QTimer.singleShot(4000, lambda: self.status_label.setText(""))


# ─────────────────────────────────────────────────────────────
# Entry point for stand-alone execution and testing
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import sys
    from PyQt6.QtWidgets import QApplication
    
    # Initialize app
    app = QApplication(sys.argv)
    
    # Load mappings
    mgr.load_mappings()
    
    # Show dialog
    dialog = CustomKeyMappingWindow()
    dialog.show()
    
    sys.exit(app.exec())