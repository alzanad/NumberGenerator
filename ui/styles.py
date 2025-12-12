
DARK_THEME = """
QMainWindow {
    background-color: #1e1e2e;
}

QWidget {
    color: #cdd6f4;
    font-family: 'Segoe UI', Tahoma, sans-serif;
    font-size: 14px;
}

/* القوائم العلوية */
QMenuBar {
    background-color: #181825;
    color: #cdd6f4;
    border-bottom: 1px solid #313244;
}
QMenuBar::item:selected {
    background-color: #313244;
}
QMenu {
    background-color: #181825;
    border: 1px solid #313244;
}
QMenu::item:selected {
    background-color: #45475a;
}

/* التسميات */
QLabel {
    font-weight: bold;
    color: #bac2de;
}

/* حقول الإدخال */
QLineEdit, QComboBox {
    background-color: #313244;
    border: 1px solid #45475a;
    border-radius: 6px;
    padding: 8px;
    color: #ffffff;
    selection-background-color: #585b70;
}
QLineEdit:focus, QComboBox:focus {
    border: 1px solid #89b4fa;
}

/* القوائم */
QListWidget {
    background-color: #181825;
    border: 1px solid #45475a;
    border-radius: 8px;
    padding: 5px;
    alternate-background-color: #1e1e2e;
}
QListWidget::item {
    padding: 8px;
    border-bottom: 1px solid #313244;
}
QListWidget::item:selected {
    background-color: #313244;
    color: #89b4fa;
    border: 1px solid #89b4fa;
    border-radius: 4px;
}

/* الأزرار */
QPushButton {
    background-color: #313244;
    color: #cdd6f4;
    border: 1px solid #45475a;
    padding: 10px 20px;
    border-radius: 6px;
    font-weight: bold;
}
QPushButton:hover {
    background-color: #45475a;
    border-color: #585b70;
}
QPushButton:pressed {
    background-color: #11111b;
}

/* الزر الأساسي (Primary) */
QPushButton#primaryBtn {
    background-color: #89b4fa;
    color: #1e1e2e;
    border: none;
}
QPushButton#primaryBtn:hover {
    background-color: #b4befe;
}

/* شريط التقدم */
QProgressBar {
    border: 1px solid #45475a;
    border-radius: 6px;
    background-color: #181825;
    text-align: center;
    height: 20px;
}
QProgressBar::chunk {
    background-color: #a6e3a1;
    border-radius: 5px;
}

/* شريط الحالة */
QStatusBar {
    background-color: #11111b;
    color: #a6adc8;
    border-top: 1px solid #313244;
}
"""
