import sys
import logging
from pathlib import Path

from app.database import SessionLocal
from app.etl.pipeline import ETLPipeline

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('etl.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def show_menu():
    """Показать меню выбора"""
    print("\n" + "="*50)
    print("ETL КОНВЕЙЕР - Загрузка данных в БД")
    print("="*50)
    print("1. Загрузить пользователей (users)")
    print("2. Загрузить сообщения (messages)")
    print("3. Загрузить чаты (chats)")
    print("4. Загрузить каналы (channels)")
    print("0. Выход")
    print("="*50)


def get_file_path(entity_type: str) -> str:
    """Получить путь к файлу"""
    # Проверяем стандартные пути
    default_paths = [
        f"data/{entity_type}_example.csv",
        f"data/{entity_type}.csv",
        f"data/{entity_type}.xlsx",
    ]
    
    for path in default_paths:
        if Path(path).exists():
            print(f"\nНайден файл: {path}")
            use_default = input("Использовать этот файл? (y/n): ").strip().lower()
            if use_default == 'y':
                return path
    
    # Запрашиваем путь вручную
    file_path = input(f"\nВведите путь к файлу для {entity_type}: ").strip()
    if not file_path:
        print("Путь не указан!")
        return None
    
    if not Path(file_path).exists():
        print(f"Файл не найден: {file_path}")
        return None
    
    return file_path


def run_etl(entity_type: str, file_path: str):
    """Запуск ETL конвейера"""
    db = SessionLocal()
    
    try:
        print(f"\nЗапуск ETL для {entity_type}...")
        pipeline = ETLPipeline(db_session=db, entity_type=entity_type)
        results = pipeline.run(file_path)
        
        # Вывод результатов
        print("\n" + "="*50)
        print("РЕЗУЛЬТАТЫ")
        print("="*50)
        print(f"Извлечено строк: {results['extracted_rows']}")
        print(f"Трансформировано: {results['transformed_rows']}")
        print(f"Создано записей: {results['loaded_rows']}")
        print(f"Пропущено: {results['stats'].get('skipped', 0)}")
        print(f"Ошибок: {len(results.get('errors'))}")
        
        if results['errors']:
            print(f"\n⚠️  Обнаружено ошибок: {len(results['errors'])}")
            print("Первые 5 ошибок:")
            for err in results['errors'][:5]:
                print(f"  - {err.get('error', 'Неизвестная ошибка')}")
        
        if results['warnings']:
            print(f"\n⚠️  Предупреждений: {len(results['warnings'])}")
        
        # Путь к отчету
        report_path = f"etl_report_{entity_type}_{Path(file_path).stem}.html"
        if Path(report_path).exists():
            print(f"\n📊 HTML отчет: {report_path}")
        
        print("="*50 + "\n")
        
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        logger.error(f"Ошибка выполнения ETL: {e}", exc_info=True)
    
    finally:
        db.close()


def main():
    """Главная функция"""
    print("ETL Конвейер для загрузки данных")
    
    while True:
        show_menu()
        choice = input("\nВыберите действие: ").strip()
        
        if choice == '0':
            print("Выход...")
            break
        
        elif choice == '1':
            file_path = get_file_path('users')
            if file_path:
                run_etl('users', file_path)
        
        elif choice == '2':
            file_path = get_file_path('messages')
            if file_path:
                run_etl('messages', file_path)
        
        elif choice == '3':
            file_path = get_file_path('chats')
            if file_path:
                run_etl('chats', file_path)
        
        elif choice == '4':
            file_path = get_file_path('channels')
            if file_path:
                run_etl('channels', file_path)
        
        else:
            print("Неверный выбор! Попробуйте снова.")
        
        input("\nНажмите Enter для продолжения...")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nПрервано пользователем. Выход...")
        sys.exit(0)

