import sys
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QLineEdit, QComboBox, QPushButton,
                             QListWidget, QProgressBar, QAction, QApplication, QMessageBox)
from PyQt5.QtCore import Qt
from core.data import get_sorted_countries, COUNTRY_DATA
from core.generator import GeneratorThread
from core.exporter import save_numbers_to_file

class NumberGeneratorApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("مولد الأرقام الاحترافي")
        self.setGeometry(100, 100, 950, 750)
        self.setLayoutDirection(Qt.RightToLeft)

        self.generator_thread = None
        self.init_ui()

    def init_ui(self):
        # --- القائمة العلوية ---
        menubar = self.menuBar()
        file_menu = menubar.addMenu("ملف")

        save_vcf = QAction("حفظ بصيغة vCard (.vcf)", self)
        save_vcf.triggered.connect(lambda: self.save_data("vcf"))
        file_menu.addAction(save_vcf)

        save_txt = QAction("حفظ بصيغة نص (.txt)", self)
        save_txt.triggered.connect(lambda: self.save_data("txt"))
        file_menu.addAction(save_txt)

        save_csv = QAction("حفظ بصيغة Excel/CSV (.csv)", self)
        save_csv.triggered.connect(lambda: self.save_data("csv"))
        file_menu.addAction(save_csv)

        file_menu.addSeparator()

        exit_action = QAction("خروج", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # --- الحاوية الرئيسية ---
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(25, 25, 25, 25)

        # --- قسم التحكم (الصف الأول) ---
        control_layout = QHBoxLayout()

        # اختيار الدولة
        self.country_combo = QComboBox()
        self.country_combo.setMinimumWidth(250)
        for code, data in get_sorted_countries():
            self.country_combo.addItem(f"{data['name']} ({code})", code)

        # تحديد الافتراضي (السعودية)
        idx = self.country_combo.findData("+966")
        if idx >= 0: self.country_combo.setCurrentIndex(idx)

        # عدد الأرقام
        self.num_entry = QLineEdit()
        self.num_entry.setPlaceholderText("العدد")
        self.num_entry.setText("100")
        self.num_entry.setFixedWidth(100)
        self.num_entry.setAlignment(Qt.AlignCenter)

        # زر التوليد
        self.generate_btn = QPushButton("بدء التوليد ⚡")
        self.generate_btn.setObjectName("primaryBtn")
        self.generate_btn.setCursor(Qt.PointingHandCursor)
        self.generate_btn.clicked.connect(self.start_generation)

        # زر الإيقاف (مخفي افتراضياً)
        self.stop_btn = QPushButton("إيقاف 🛑")
        self.stop_btn.setVisible(False)
        self.stop_btn.clicked.connect(self.stop_generation)

        control_layout.addWidget(QLabel("الدولة:"))
        control_layout.addWidget(self.country_combo)
        control_layout.addWidget(QLabel("الكمية:"))
        control_layout.addWidget(self.num_entry)
        control_layout.addWidget(self.generate_btn)
        control_layout.addWidget(self.stop_btn)

        main_layout.addLayout(control_layout)

        # --- قائمة النتائج ---
        self.result_list = QListWidget()
        self.result_list.setSelectionMode(QListWidget.ExtendedSelection)
        self.result_list.setAlternatingRowColors(True)
        self.result_list.itemDoubleClicked.connect(self.copy_single_item)
        main_layout.addWidget(self.result_list)

        # --- شريط التقدم ---
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFormat("%v / %m (%p%)")
        main_layout.addWidget(self.progress_bar)

        # --- الأزرار السفلية ---
        bottom_layout = QHBoxLayout()

        self.copy_all_btn = QPushButton("نسخ الكل للحافظة")
        self.copy_all_btn.clicked.connect(self.copy_all)

        self.clear_list_btn = QPushButton("تفريغ القائمة")
        self.clear_list_btn.clicked.connect(self.clear_list)

        bottom_layout.addWidget(self.copy_all_btn)
        bottom_layout.addStretch()
        bottom_layout.addWidget(self.clear_list_btn)

        main_layout.addLayout(bottom_layout)

        # --- شريط الحالة ---
        self.status_bar = self.statusBar()
        self.status_bar.showMessage("مرحباً بك. اختر الدولة والعدد ثم اضغط بدء.")

    def start_generation(self):
        try:
            count = int(self.num_entry.text())
            if count <= 0 or count > 100000: # رفعنا الحد لأن الأداء تحسن
                raise ValueError
        except ValueError:
            self.status_bar.showMessage("خطأ: يرجى إدخال عدد صحيح بين 1 و 100,000.", 4000)
            return

        # تهيئة الواجهة
        self.result_list.clear()
        self.progress_bar.setMaximum(count)
        self.progress_bar.setValue(0)
        self.toggle_ui_state(generating=True)

        country_code = self.country_combo.currentData()

        # تشغيل الـ Thread
        self.generator_thread = GeneratorThread(country_code, count)
        self.generator_thread.result_signal.connect(self.add_batch_numbers)
        self.generator_thread.progress_signal.connect(self.update_progress)
        self.generator_thread.finished_signal.connect(self.generation_finished)
        self.generator_thread.error_signal.connect(self.show_error_msg)
        self.generator_thread.start()

        self.status_bar.showMessage("جاري العمل... يرجى الانتظار ⏳")

    def stop_generation(self):
        if self.generator_thread:
            self.generator_thread.stop()
            self.status_bar.showMessage("جاري الإيقاف...")

    def add_batch_numbers(self, numbers):
        # إضافة دفعة كاملة مرة واحدة أسرع من إضافة عنصر عنصر
        self.result_list.addItems(numbers)
        # التمرير لأسفل تلقائياً
        self.result_list.scrollToBottom()

    def update_progress(self, val):
        self.progress_bar.setValue(val)

    def generation_finished(self, total):
        self.toggle_ui_state(generating=False)
        self.status_bar.showMessage(f"تم الانتهاء! تم توليد {total} رقم.", 5000)
        self.generator_thread = None

    def show_error_msg(self, msg):
        self.status_bar.showMessage(msg, 6000)

    def toggle_ui_state(self, generating):
        self.generate_btn.setVisible(not generating)
        self.stop_btn.setVisible(generating)
        self.country_combo.setEnabled(not generating)
        self.num_entry.setEnabled(not generating)
        self.clear_list_btn.setEnabled(not generating)
        self.copy_all_btn.setEnabled(not generating)

    def copy_single_item(self, item):
        text = item.text()
        QApplication.clipboard().setText(text)
        self.status_bar.showMessage(f"تم النسخ: {text}", 2000)

    def copy_all(self):
        if self.result_list.count() == 0:
            return

        # تجميع النص بسرعة
        items = [self.result_list.item(i).text() for i in range(self.result_list.count())]
        QApplication.clipboard().setText("\n".join(items))
        self.status_bar.showMessage(f"تم نسخ {len(items)} رقم للحافظة.", 3000)

    def clear_list(self):
        self.result_list.clear()
        self.progress_bar.setValue(0)
        self.status_bar.showMessage("تم تفريغ القائمة.", 2000)

    def save_data(self, fmt):
        items = [self.result_list.item(i).text() for i in range(self.result_list.count())]
        country_code = self.country_combo.currentData()
        country_name = COUNTRY_DATA[country_code]["name"]

        success, msg = save_numbers_to_file(self, items, country_name, fmt)
        self.status_bar.showMessage(msg, 5000)
