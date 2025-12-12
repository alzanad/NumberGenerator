import os
import vobject
from PyQt5.QtWidgets import QFileDialog, QMessageBox

def save_numbers_to_file(parent, numbers_list, country_name, file_format):
    if not numbers_list:
        return False, "لا توجد أرقام لحفظها."

    count = len(numbers_list)
    safe_country = country_name.replace(" ", "_")
    default_filename = f"Contact_{safe_country}_{count}.{file_format}"

    options = QFileDialog.Options()
    file_filter = ""
    if file_format == "vcf":
        file_filter = "vCard Files (*.vcf)"
    elif file_format == "csv":
        file_filter = "CSV Files (*.csv)"
    else:
        file_filter = "Text Files (*.txt)"

    file_path, _ = QFileDialog.getSaveFileName(parent, "حفظ الملف", default_filename, file_filter, options=options)

    if not file_path:
        return False, "تم إلغاء الحفظ."

    try:
        with open(file_path, "w", encoding="utf-8") as f:
            if file_format == "vcf":
                for i, number in enumerate(numbers_list, start=1):
                    vcard = vobject.vCard()
                    vcard.add("tel").value = number
                    vcard.add("fn").value = f"جهة اتصال {i}"
                    f.write(vcard.serialize())

            elif file_format == "csv":
                f.write("Phone Number\n")
                for number in numbers_list:
                    f.write(f"{number}\n")

            else: # txt
                f.write("\n".join(numbers_list))

        return True, f"تم حفظ {count} رقم في:\n{os.path.basename(file_path)}"
    except Exception as e:
        return False, f"خطأ أثناء الحفظ: {str(e)}"
