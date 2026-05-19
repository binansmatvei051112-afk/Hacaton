import pymysql
from database import DB_CONFIG  # Отлично, что вынес конфиг в отдельный файл!

def reset_database():
    connection = pymysql.connect(**DB_CONFIG)
    try:
        with connection.cursor() as cursor:
            # Отключаем проверку внешних ключей
            cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")
            
            print("Удаляем старые таблицы...")
            
            # 1. Сначала удаляем дочерние таблицы (которые ссылаются на другие)
            cursor.execute("DROP TABLE IF EXISTS themes;")
            cursor.execute("DROP TABLE IF EXISTS evaluation_criteria;")
            cursor.execute("DROP TABLE IF EXISTS program_contents;") # <-- ДОБАВЛЕНО (Шаг 8)
            
            # 2. Затем удаляем родительские таблицы
            cursor.execute("DROP TABLE IF EXISTS programs;")
            cursor.execute("DROP TABLE IF EXISTS dict_normative;")
            cursor.execute("DROP TABLE IF EXISTS dict_age_groups;")
            cursor.execute("DROP TABLE IF EXISTS users;") # <-- Добавь, если нужно полностью сбросить и юзеров
            
            # Включаем проверку обратно
            cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")
            
        connection.commit()
        print("База данных успешно очищена!")
    except Exception as e:
        print(f"Произошла ошибка при очистке: {e}")
    finally:
        connection.close()

if __name__ == "__main__":
    reset_database()