import os
from docxtpl import DocxTemplate

def create_pro_doc(context_data, template_filename="hackathon_template_clean.docx", output_filename="ready_program.docx"):
    if not os.path.exists(template_filename):
        raise FileNotFoundError(f"Критическая ошибка: Шаблон '{template_filename}' не найден!")
    
    # Загружаем шаблон
    doc = DocxTemplate(template_filename)
    
    # Заполняем его данными из словаря context_data
    doc.render(context_data)
    
    # Сохраняем готовый документ
    doc.save(output_filename)
    return output_filename