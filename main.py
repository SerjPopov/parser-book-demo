#!/usr/bin/env python3
"""
Главный скрипт для управления скачиванием и обработкой страниц книг
"""

import os
import sys
import subprocess
from pathlib import Path

def clear_pages():
    """Очищает директорию со страницами"""
    output_dir = os.getenv('OUTPUT_DIR', 'pages')
    if os.path.exists(output_dir):
        import shutil
        shutil.rmtree(output_dir)
        print(f"🗑️  Директория {output_dir} очищена")
    else:
        print(f"📁 Директория {output_dir} не существует")

def download_pages():
    """Запускает скачивание страниц"""
    print("📥 Начинаю скачивание страниц...")
    try:
        result = subprocess.run([sys.executable, 'download_pages.py'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Скачивание завершено успешно")
            print(result.stdout)
        else:
            print("❌ Ошибка при скачивании:")
            print(result.stderr)
    except Exception as e:
        print(f"❌ Ошибка запуска скрипта: {e}")

def convert_to_pdf():
    """Преобразует изображения в PDF"""
    print("📄 Начинаю преобразование в PDF...")
    try:
        result = subprocess.run([sys.executable, 'convert_to_pdf.py'], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Преобразование в PDF завершено")
            print(result.stdout)
        else:
            print("❌ Ошибка при преобразовании:")
            print(result.stderr)
    except Exception as e:
        print(f"❌ Ошибка запуска скрипта: {e}")

def show_help():
    """Показывает справку"""
    print("""
📚 Book Pages Manager - Доступные команды:

🗑️  очистка     - Очистить директорию со страницами
📥 загрузка     - Скачать страницы книги
📄 pdf         - Преобразовать изображения в PDF
❓  помощь      - Показать эту справку

Пример использования:
python main.py загрузка
python main.py очистка
python main.py pdf
""")

def main():
    if len(sys.argv) < 2:
        show_help()
        return
    
    command = sys.argv[1].lower()
    
    if command in ['очистка', 'clear', 'clean']:
        clear_pages()
    elif command in ['загрузка', 'download', 'load']:
        download_pages()
    elif command in ['pdf', 'convert', 'преобразование']:
        convert_to_pdf()
    elif command in ['помощь', 'help', '?']:
        show_help()
    else:
        print(f"❌ Неизвестная команда: {command}")
        show_help()

if __name__ == "__main__":
    main()