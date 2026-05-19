from docxtpl import DocxTemplate

def generate_test_doc():
    doc = DocxTemplate(r"C:\Users\Study\Desktop\Hacaton\Хакатон (2) — копия.docx")

    context = {
        "protocol_number": "123/П-26",
        "protocol_date": "20.05.2026",
        "director_name": "Иванов И.И.",
        "order_text": "№55-од от 21.05.2026",
        "program_name": "Основы веб-разработки: от идеи до запуска",
        "direction": "Техническая",
        "age_categore": "14-17 лет",   # или "age_category"
        "total_hours": 46,
        "education_form": "Очная",
        "year": "2026",
        "developers": "Петров П.П., Сидоров С.С.",
        "relevance_paragraph": "Программа актуальна в связи с цифровизацией экономики.",
        "target_audience_description": "Учащиеся 8-11 классов.",
        "goal": "Формирование у учащихся практических навыков веб-разработки.",
        "tasks": ["Изучить HTML/CSS", "Освоить Python", "Создать проект"],
        "subject_outcomes": ["Умение верстать сайты", "Понимание архитектуры"],
        "meta_outcomes": ["Навыки командной работы", "Критическое мышление"],
        "personal_outcomes": ["Ответственность", "Стремление к саморазвитию"],
        "knowledge_items": ["Теги HTML5", "Синтаксис Python", "HTTP-запросы"],
        "skill_items": ["Работа в VS Code", "Деплой на хостинг"],
        "interim_assessment": "Тестирование и проверка домашних заданий",
        "class_schedule_mode": "2 раза в неделю по 2 ак. часа",
        "edu_org_features": "Занятия в компьютерном классе с интернетом.",
        "final_assessment_form": "Защита командного проекта",
        "pass_score": 15,
        "book_list": [
            {"author": "Дакетт, Дж.", "title": "HTML и CSS", "publisher": "Эксмо", "year": "2019"},
            {"author": "Лутц, М.", "title": "Изучаем Python", "publisher": "Питер", "year": "2021"}
        ],
        # Заглушки для таблиц (пока оставим как есть)
        "table_utp": "Здесь будет таблица УТП",
        "table_hours": "Здесь будет таблица часов",
        "table_matrix": "Здесь будет матрица",
        "table_content": "Здесь будет содержание",
        "table_criteria": "Здесь будут критерии"
    }

    try:
        doc.render(context)
        doc.save("test_result1.docx")
        print("✅ Документ успешно сохранён как test_result.docx")
    except Exception as e:
        print(f"❌ Ошибка при генерации: {e}")

if __name__ == "__main__":
    generate_test_doc()