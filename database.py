import pymysql
import pymysql.cursors
from contextlib import contextmanager
import json

DB_CONFIG = {
    'host': '45.89.65.203',  # Сюда лучше передавать os.environ.get('DB_HOST')
    'user': 'Matvei',
    'password': 'Matvei051112', # Пароль после хакатона обязательно смени!
    'database': 'hocaton_db',
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}

@contextmanager
def get_db_connection():
    connection = pymysql.connect(**DB_CONFIG)
    try:
        yield connection
    finally:
        connection.close()

def init_db():
    """Создание таблиц со всеми нужными полями по ТЗ."""
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            # 1. Таблица пользователей
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(50) UNIQUE NOT NULL,
                    password_hash VARCHAR(255) NOT NULL
                ) ENGINE=InnoDB;
            ''')
            
            # 2. Справочник: Возрастные группы и лимиты по СанПиН
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS dict_age_groups (
                    id INT PRIMARY KEY,
                    range_text VARCHAR(50) NOT NULL,
                    max_day_h INT NOT NULL,
                    max_week_h INT NOT NULL
                ) ENGINE=InnoDB;
            ''')
            
            # 3. Справочник: Нормативные документы
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS dict_normative (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    doc_text TEXT NOT NULL
                ) ENGINE=InnoDB;
            ''')

            # 4. Основная таблица Программ (Расширенная под Шаги 6 и 7)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS programs (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT NOT NULL,
                    title VARCHAR(255) NOT NULL,
                    direction VARCHAR(100), 
                    age_group_id INT, 
                    total_hours INT,
                    study_form VARCHAR(100),
                    academic_year VARCHAR(20),
                    developers TEXT,
                    
                    -- Грифы утверждения
                    protocol_name VARCHAR(255) DEFAULT 'Протокол педсовета',
                    protocol_num VARCHAR(50),
                    protocol_date VARCHAR(100),
                    director_name VARCHAR(255) DEFAULT 'А.А Шестаков',
                    order_num VARCHAR(255),
                    
                    -- Содержание (Шаг 3-4)
                    normative_docs JSON, 
                    relevance TEXT,
                    goal TEXT,
                    tasks TEXT,
                    results_subject TEXT,
                    results_meta TEXT,
                    results_personal TEXT,
                    
                    -- Организационные условия
                    intermediate_attestation VARCHAR(255),
                    schedule_mode VARCHAR(255),
                    org_features TEXT,
                    final_attestation VARCHAR(255),
                    equipment JSON,
                    
                    -- НОВЫЕ ПОЛЯ: Шаг 6 (Формы и критерии контроля)
                    control_forms JSON, -- Массив выбранных чекбоксов control_forms[]
                    control_general_rules TEXT,
                    final_assessment_rules TEXT,
                    final_control_form TEXT,
                    final_assessment_procedure TEXT,
                    passed_description TEXT,
                    failed_description TEXT,
                    presentation_requirements TEXT,
                    project_description TEXT,
                    pass_score INT DEFAULT 10,
                    
                    -- НОВЫЕ ПОЛЯ: Шаг 7 (Календарный график)
                    calendar_note VARCHAR(255),
                    total_days INT DEFAULT 8,
                    calendar_matrix JSON, -- Для сохранения распределения часов по дням (матрица)
                    
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                    FOREIGN KEY (age_group_id) REFERENCES dict_age_groups(id) ON DELETE SET NULL
                ) ENGINE=InnoDB;
            ''')

            # 5. Таблица Тем учебного плана (Шаг 4)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS themes (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    program_id INT,
                    theme_num VARCHAR(20),
                    theme_title TEXT,
                    theory_hours INT DEFAULT 0,
                    practice_hours INT DEFAULT 0,
                    attestation_form VARCHAR(255),
                    content_description TEXT,
                    FOREIGN KEY (program_id) REFERENCES programs(id) ON DELETE CASCADE
                ) ENGINE=InnoDB;
            ''')

            # 6. Таблица: Критерии оценки проектов (Шаг 6)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS evaluation_criteria (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    program_id INT,
                    criteria_name VARCHAR(255),
                    result_desc TEXT,
                    score INT DEFAULT 0,
                    FOREIGN KEY (program_id) REFERENCES programs(id) ON DELETE CASCADE
                ) ENGINE=InnoDB;
            ''')
            
            # 7. НОВАЯ ТАБЛИЦА: Детальное содержание программы (Шаг 8)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS program_contents (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    program_id INT,
                    content_title TEXT,
                    total_hours INT DEFAULT 0,
                    FOREIGN KEY (program_id) REFERENCES programs(id) ON DELETE CASCADE
                ) ENGINE=InnoDB;
            ''')
            
            # --- ЗАПОЛНЕНИЕ СПРАВОЧНИКОВ ---
            cursor.execute("SELECT COUNT(*) as cnt FROM dict_age_groups")
            if cursor.fetchone()['cnt'] == 0:
                cursor.executemany("""
                    INSERT INTO dict_age_groups (id, range_text, max_day_h, max_week_h) 
                    VALUES (%s, %s, %s, %s)
                """, [
                    (1, "7-10 лет", 4, 10),
                    (2, "11-14 лет", 5, 12),
                    (3, "15-17 лет", 6, 15),
                    (4, "10-17 лет", 6, 15)
                ])
                
            cursor.execute("SELECT COUNT(*) as cnt FROM dict_normative")
            if cursor.fetchone()['cnt'] == 0:
                docs = [
                    ("Федеральный закон от 29.12.2012 г. №273 «Об образовании в Российской Федерации»",),
                    ("Приказ Минпросвещения России № 629 от 27.07.2022",),
                    ("Методические рекомендации по проектированию дополнительных общеразвивающих программ (письмо № 09-3242 от 18.11.2015)",),
                    ("ФГОС среднего общего образования (приказ №413)",),
                    ("ФГОС основного общего образования (приказ №287)",),
                    ("СанПиН 2.4.3648-20",),
                    ("Устав Образовательного центра «Персей»",),
                    ("Положение о разработке и реализации дополнительных общеразвивающих программ",)
                ]
                cursor.executemany("INSERT INTO dict_normative (doc_text) VALUES (%s)", docs)

        conn.commit()

# ==========================================
# ФУНКЦИИ АВТОРИЗАЦИИ И СПРАВОЧНИКОВ
# ==========================================
def get_user_by_username(username: str):
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
            return cursor.fetchone()

def create_user(username: str, password_hash: str):
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            try:
                cursor.execute(
                    "INSERT INTO users (username, password_hash) VALUES (%s, %s)", 
                    (username, password_hash)
                )
                conn.commit()
                return cursor.lastrowid
            except pymysql.err.IntegrityError:
                return None

def get_dictionaries():
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM dict_age_groups")
            age_groups = cursor.fetchall()
            cursor.execute("SELECT * FROM dict_normative")
            normative = cursor.fetchall()
            return {"age_groups": age_groups, "normative": normative}

def get_user_programs(user_id):
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT id, title, created_at FROM programs WHERE user_id = %s ORDER BY created_at DESC", (user_id,))
            return cursor.fetchall()

def delete_program(program_id):
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM programs WHERE id = %s", (program_id,))
        conn.commit()

# ==========================================
# МОДЕРНИЗИРОВАННЫЕ ФУНКЦИИ ДЛЯ СБОРКИ ДАННЫХ
# ==========================================
def save_full_program(user_id: int, p: dict, themes: list = None, criteria: list = None, contents: list = None) -> int:
    """
    Сохраняет абсолютно все элементы формы (включая Шаги 6, 7, 8) в транзакции.
    """
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            sql_program = """
                INSERT INTO programs (
                    user_id, title, direction, age_group_id, total_hours, study_form, academic_year, developers,
                    protocol_name, protocol_num, protocol_date, director_name, order_num,
                    normative_docs, relevance, goal, tasks, results_subject, results_meta, results_personal,
                    intermediate_attestation, schedule_mode, org_features, final_attestation, equipment,
                    
                    -- Новые поля Шаг 6, 7
                    control_forms, control_general_rules, final_assessment_rules, final_control_form,
                    final_assessment_procedure, passed_description, failed_description, 
                    presentation_requirements, project_description, pass_score,
                    calendar_note, total_days, calendar_matrix
                ) VALUES (
                    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
                )
            """
            cursor.execute(sql_program, (
                user_id, p['title'], p.get('direction'), p.get('age_group_id'), p.get('total_hours'), p.get('study_form'), p.get('academic_year'), p.get('developers'),
                p.get('protocol_name'), p.get('protocol_num'), p.get('protocol_date'), p.get('director_name'), p.get('order_num'),
                json.dumps(p.get('normative_docs', [])), p.get('relevance'), p.get('goal'), p.get('tasks'),
                p.get('results_subject'), p.get('results_meta'), p.get('results_personal'),
                p.get('intermediate_attestation'), p.get('schedule_mode'), p.get('org_features'), p.get('final_attestation'),
                json.dumps(p.get('equipment', [])),
                
                # Запись полей Шага 6 и 7
                json.dumps(p.get('control_forms', [])), # Массив строк с чекбоксов
                p.get('control_general_rules'),
                p.get('final_assessment_rules'),
                p.get('final_control_form'),
                p.get('final_assessment_procedure'),
                p.get('passed_description'),
                p.get('failed_description'),
                p.get('presentation_requirements'),
                p.get('project_description'),
                p.get('pass_score', 10),
                p.get('calendar_note'),
                p.get('total_days', 8),
                json.dumps(p.get('calendar_matrix', {})) # Сетка часов
            ))
            program_id = cursor.lastrowid

            # Сохранение Тем (Шаг 4)
            if themes:
                sql_theme = """
                    INSERT INTO themes (
                        program_id, theme_num, theme_title, theory_hours, practice_hours, attestation_form, content_description
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s)
                """
                theme_data = [
                    (program_id, t.get('theme_num'), t.get('theme_title'), t.get('theory_hours', 0), t.get('practice_hours', 0), t.get('attestation_form'), t.get('content_description'))
                    for t in themes
                ]
                cursor.executemany(sql_theme, theme_data)
            
            # Сохранение динамических критериев оценки (Шаг 6)
            if criteria:
                sql_criteria = """
                    INSERT INTO evaluation_criteria (program_id, criteria_name, result_desc, score)
                    VALUES (%s, %s, %s, %s)
                """
                criteria_data = [
                    (program_id, c.get('criteria_name'), c.get('result_desc'), c.get('score', 0))
                    for c in criteria
                ]
                cursor.executemany(sql_criteria, criteria_data)

            # Сохранение строк таблицы содержания программы (Шаг 8)
            if contents:
                sql_contents = """
                    INSERT INTO program_contents (program_id, content_title, total_hours)
                    VALUES (%s, %s, %s)
                """
                content_data = [
                    (program_id, row.get('content_title'), row.get('total_hours', 0))
                    for row in contents
                ]
                cursor.executemany(sql_contents, content_data)
            
            conn.commit()
            return program_id

def get_full_program_data(program_id: int):
    """Собирает абсолютно все данные программы из разных таблиц для генератора документов."""
    with get_db_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM programs WHERE id = %s", (program_id,))
            program = cursor.fetchone()
            if not program:
                return None
                
            # Десериализация JSON-полей
            program['normative_docs'] = json.loads(program['normative_docs'] or '[]')
            program['equipment'] = json.loads(program['equipment'] or '[]')
            program['control_forms'] = json.loads(program['control_forms'] or '[]')
            program['calendar_matrix'] = json.loads(program['calendar_matrix'] or '{}')
            
            # Подгружаем связанные таблицы
            cursor.execute("SELECT * FROM themes WHERE program_id = %s ORDER BY id ASC", (program_id,))
            program['themes'] = cursor.fetchall()
            
            cursor.execute("SELECT * FROM evaluation_criteria WHERE program_id = %s ORDER BY id ASC", (program_id,))
            program['criteria'] = cursor.fetchall()
            
            cursor.execute("SELECT * FROM program_contents WHERE program_id = %s ORDER BY id ASC", (program_id,))
            program['contents'] = cursor.fetchall()
            
            return program

if __name__ == "__main__":
    init_db()
    print("База данных успешно обновлена, добавлены таблицы и поля для Шагов 6, 7 и 8!")