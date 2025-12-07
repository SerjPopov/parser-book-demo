import requests
import os
import re
import subprocess
from urllib.parse import urljoin
from dotenv import load_dotenv

# Загружаем переменные окружения из .env файла
load_dotenv()

def extract_page_pattern(url):
    """
    Извлекает паттерн для номеров страниц из URL
    """
    # Ищем паттерн типа page0008_2, page0008, page008 и т.д.
    match = re.search(r'(page\d+)(?:_\d+)?', url)
    if match:
        page_part = match.group(1)
        # Определяем количество цифр в номере страницы
        page_number_match = re.search(r'\d+', page_part)
        if page_number_match:
            page_number = page_number_match.group()
            padding = len(page_number)
            return page_part, padding
    return None, 0

def generate_url_pattern(original_url, page_part, padding):
    """
    Генерирует паттерн URL для замены номеров страниц
    """
    # Заменяем конкретный номер страницы на плейсхолдер
    pattern = re.sub(r'(page)\d+', f'\\1{{page:0{padding}d}}', original_url)
    return pattern

def extract_base_url(curl_command):
    """
    Извлекает базовый URL из CURL команды для определения паттерна страниц
    """
    try:
        # Убираем обратные слэши и объединяем строки
        lines = []
        for line in curl_command.split('\n'):
            line = line.strip()
            if line and not line.startswith('#'):
                if line.endswith('\\'):
                    line = line[:-1].strip()
                lines.append(line)
        
        curl_line = ' '.join(lines)
        
        # Простое извлечение URL - первое слово после curl
        parts = curl_line.split()
        if len(parts) > 1 and parts[0] == 'curl':
            return parts[1].strip('"\'')
        
        return None
    except Exception as e:
        print(f"❌ Ошибка извлечения URL: {e}")
        return None

def create_curl_for_page(original_curl, new_url):
    """
    Создает CURL команду для новой страницы, заменяя URL в оригинальной команде
    """
    try:
        # Убираем обратные слэши и объединяем строки
        lines = []
        for line in original_curl.split('\n'):
            line = line.strip()
            if line and not line.startswith('#'):
                if line.endswith('\\'):
                    line = line[:-1].strip()
                lines.append(line)
        
        curl_line = ' '.join(lines)
        
        # Находим и заменяем URL
        parts = curl_line.split()
        if len(parts) > 1 and parts[0] == 'curl':
            new_parts = [parts[0]]
            new_parts.append(f"'{new_url}'")
            new_parts.extend(parts[2:])
            return ' '.join(new_parts)
        
        return None
    except Exception as e:
        print(f"❌ Ошибка создания CURL: {e}")
        return None

def execute_curl(curl_command, output_file):
    """
    Выполняет CURL команду и сохраняет результат в файл
    """
    try:
        result = subprocess.run(curl_command, shell=True, capture_output=True, timeout=30)
        
        if result.returncode == 0:
            # Проверяем что мы получили (изображение или HTML)
            content = result.stdout
            content_type = 'unknown'
            
            # Пытаемся определить тип контента
            if content.startswith(b'\xFF\xD8\xFF'):
                content_type = 'JPEG'
            elif content.startswith(b'\x89PNG\r\n\x1a\n'):
                content_type = 'PNG'
            elif content.startswith(b'<!DOCTYPE') or content.startswith(b'<html'):
                content_type = 'HTML'
            
            print(f"📄 Тип контента: {content_type}, размер: {len(content)} байт")
            
            # Если это HTML, покажем первые байты для отладки
            if content_type == 'HTML':
                print(f"🔍 Начало ответа: {content[:200]}")
            
            with open(output_file, 'wb') as f:
                f.write(content)
            return True
        else:
            print(f"❌ CURL ошибка: {result.stderr.decode()}")
            return False
    except subprocess.TimeoutExpired:
        print(f"❌ Таймаут выполнения CURL")
        return False
    except Exception as e:
        print(f"❌ Ошибка выполнения CURL: {e}")
        return False

def download_book_pages(start_page=1, end_page=10, output_dir="pages"):
    """
    Скачивает страницы книги используя CURL команды из .env файла
    
    Args:
        start_page: Начальная страница (по умолчанию 1)
        end_page: Конечная страница (по умолчанию 10)
        output_dir: Директория для сохранения изображений
    """
    
    # Создаем директорию для сохранения
    os.makedirs(output_dir, exist_ok=True)
    
    # Получаем CURL команду из .env
    original_curl = os.getenv('CURL_COMMAND')
    
    if not original_curl:
        print("❌ CURL_COMMAND не указана в .env файле")
        return
    
    # Извлекаем базовый URL для определения паттерна
    base_url = extract_base_url(original_curl)
    
    if not base_url:
        print("❌ Не удалось извлечь URL из CURL команды")
        return
    
    print(f"🔗 Базовый URL: {base_url}")
    print("📋 Используется оригинальная CURL команда с заменой URL")
    
    # Извлекаем паттерн страниц из URL
    page_part, padding = extract_page_pattern(base_url)
    if not page_part:
        print("❌ Не удалось определить паттерн страниц в URL")
        return
    
    # Генерируем паттерн для URL
    url_pattern = generate_url_pattern(base_url, page_part, padding)
    print(f"🔍 Обнаружен паттерн страниц: {page_part} (padding: {padding})")
    print(f"🔗 Базовый URL: {base_url}")
    print(f"🔗 Паттерн URL: {url_pattern}")
    
    # Показываем первые несколько URL для проверки
    print("📋 Первые 5 URL которые будут запрошены:")
    for i in range(1, 6):
        test_url = url_pattern.format(page=i)
        print(f"   {i}: {test_url}")
    
    # Проверяем первую страницу перед началом
    print("\n🔍 Проверяю первую страницу...")
    test_curl = create_curl_for_page(original_curl, url_pattern.format(page=1))
    if test_curl:
        result = subprocess.run(test_curl, shell=True, capture_output=True, timeout=10)
        if result.returncode == 0:
            content = result.stdout
            print(f"🔍 Ответ сервера: {content[:100]}")
            if not (b'404' in content or b'Not Found' in content or b'<!DOCTYPE' in content):
                print("✅ Первая страница найдена")
            else:
                print("❌ Первая страница не найдена! Проверьте паттерн URL")
                return
        else:
            print(f"❌ Ошибка проверки первой страницы: {result.stderr.decode()}")
            return
    else:
        print("🚀 Начинаю скачивание...")
    
    for page_num in range(start_page, end_page + 1):
        # Формируем URL с номером страницы
        new_url = url_pattern.format(page=page_num)
        
        # Создаем CURL команду для новой страницы
        page_curl = create_curl_for_page(original_curl, new_url)
        
        if not page_curl:
            print(f"❌ Не удалось создать CURL для страницы {page_num}")
            continue
        
        try:
            print(f"Скачиваю страницу {page_num}...")
            
            # Сохраняем изображение в оригинальном формате (из URL)
            url_extension = new_url.split('.')[-2].split('?')[0]  # Берем расширение перед параметрами
            if url_extension.lower() in ['jpg', 'jpeg', 'png', 'gif', 'webp']:
                extension = url_extension.lower()
                if extension == 'jpeg':
                    extension = 'jpg'
            else:
                extension = 'jpg'  # по умолчанию
            
            filename = f"page{page_num:04d}.{extension}"
            filepath = os.path.join(output_dir, filename)
            
            # Выполняем CURL команду
            if execute_curl(page_curl, filepath):
                # Проверяем что файл не является 404 ошибкой
                if os.path.exists(filepath):
                    file_size = os.path.getsize(filepath)
                    if file_size < 1000:  # Если файл слишком маленький, вероятно это HTML ошибка
                        with open(filepath, 'rb') as f:
                            content = f.read(200)  # Читаем первые 200 байт
                            if b'404' in content or b'Not Found' in content or b'<!DOCTYPE' in content:
                                print(f"✗ Страница {page_num} не найдена (404 ошибка)")
                                os.remove(filepath)
                                break
                    print(f"✓ Страница {page_num} сохранена как {filename}")
            else:
                print(f"✗ Ошибка при скачивании страницы {page_num}")
                break
                
        except Exception as e:
            print(f"✗ Ошибка для страницы {page_num}: {e}")
            continue
    
    print(f"Завершено. Страницы сохранены в директории: {output_dir}")

if __name__ == "__main__":
    # ===== НАСТРОЙКИ ИЗ .env ФАЙЛА =====
    start_page = int(os.getenv('START_PAGE', 1))
    end_page = int(os.getenv('END_PAGE', 50))
    output_dir = os.getenv('OUTPUT_DIR', 'pages')
    
    # ====================
    
    download_book_pages(start_page=start_page, end_page=end_page, output_dir=output_dir)