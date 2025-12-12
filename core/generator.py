import random
from PyQt5.QtCore import QThread, pyqtSignal
from phonenumbers import parse, is_valid_number, NumberParseException
from core.data import COUNTRY_DATA

class GeneratorThread(QThread):
    progress_signal = pyqtSignal(int)
    result_signal = pyqtSignal(list) # إرسال دفعة من الأرقام لتحسين الأداء
    finished_signal = pyqtSignal(int) # العدد الفعلي المولد
    error_signal = pyqtSignal(str)

    def __init__(self, country_code, count):
        super().__init__()
        self.country_code = country_code
        self.count = count
        self.is_running = True

    def run(self):
        prefix_data = COUNTRY_DATA.get(self.country_code)
        if not prefix_data:
            self.error_signal.emit("رمز الدولة غير معروف.")
            return

        prefixes = prefix_data["prefixes"]
        total_length = prefix_data["length"]

        generated_set = set()
        max_attempts = self.count * 10
        attempts = 0
        current_generated = 0

        batch_size = 50 # نرسل الأرقام للواجهة في دفعات لعدم تجميدها
        batch = []

        while current_generated < self.count and attempts < max_attempts and self.is_running:
            try:
                # 1. البناء السريع للرقم
                prefix = random.choice(prefixes)
                # استخدام choices أسرع من حلقة for string
                remaining_len = total_length - len(prefix)
                digits = random.choices("0123456789", k=remaining_len)

                # تجميع الرقم
                raw_number = self.country_code + prefix + "".join(digits)

                if raw_number in generated_set:
                    attempts += 1
                    continue

                # 2. التحقق (Validation)
                # التحقق باستخدام phonenumbers مكلف، لذا نتحقق فقط إذا لزم الأمر
                # ولكن لضمان الجودة سنقوم به
                parsed_number = parse(raw_number, None)
                if is_valid_number(parsed_number):
                    generated_set.add(raw_number)
                    batch.append(raw_number)
                    current_generated += 1

                    # إرسال الدفعة
                    if len(batch) >= batch_size:
                        self.result_signal.emit(batch)
                        self.progress_signal.emit(current_generated)
                        batch = [] # تصفير الدفعة

                attempts += 1

            except NumberParseException:
                attempts += 1
                continue
            except Exception as e:
                print(f"Error: {e}")
                attempts += 1

        # إرسال ما تبقى في الدفعة
        if batch:
            self.result_signal.emit(batch)
            self.progress_signal.emit(current_generated)

        if current_generated < self.count and self.is_running:
            self.error_signal.emit(f"تنبيه: تم توليد {current_generated} فقط (قد تكون الاحتمالات استنفدت).")

        self.finished_signal.emit(current_generated)

    def stop(self):
        self.is_running = False
