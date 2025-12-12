import sys
import os

# إضافة المجلد الحالي إلى مسار البحث للتأكد من استيراد الحزم بشكل صحيح
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QFont
from ui.main_window import NumberGeneratorApp
from ui.styles import DARK_THEME

if __name__ == "__main__":
    app = QApplication(sys.argv)

    # تطبيق الثيم
    app.setStyleSheet(DARK_THEME)

    # تعيين الخط العام
    font = QFont("Segoe UI", 10)
    app.setFont(font)

    window = NumberGeneratorApp()
    window.show()
    sys.exit(app.exec_())
