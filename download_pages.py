import requests
import os
import re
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

def download_book_pages(base_url, start_page=1, end_page=10, output_dir="pages"):
    """
    Скачивает страницы книги по URL с изменением номера страницы
    
    Args:
        base_url: Базовый URL с плейсхолдером {page} для номера страницы
        start_page: Начальная страница (по умолчанию 1)
        end_page: Конечная страница (по умолчанию 10)
        output_dir: Директория для сохранения изображений
    """
    
    # Создаем директорию для сохранения
    os.makedirs(output_dir, exist_ok=True)
    
    # Заголовки из вашего curl запроса
    headers = {
        'Accept': 'image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8',
        'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7',
        'Cache-Control': 'no-cache',
        'Connection': 'keep-alive',
        'Pragma': 'no-cache',
        'Referer': 'https://history-lib.ru/cache/medialib2/6be597b1e3b60bcf/book.html',
        'Sec-Fetch-Dest': 'image',
        'Sec-Fetch-Mode': 'no-cors',
        'Sec-Fetch-Site': 'same-origin',
        'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36',
        'sec-ch-ua': '"Google Chrome";v="143", "Chromium";v="143", "Not A(Brand";v="24"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Linux"'
    }
    
    # Cookies из вашего запроса
    cookies = {
        '0033cc8b45ae3cd2943b785b5264dd80': '3v7hcnkkrdb084dii7aqigkm86',
        'plg_system_webauth': '1'
    }
    
    session = requests.Session()
    session.headers.update(headers)
    session.cookies.update(cookies)
    
    # Извлекаем паттерн страниц из URL
    page_part, padding = extract_page_pattern(base_url)
    if not page_part:
        print("❌ Не удалось определить паттерн страниц в URL")
        return
    
    # Генерируем паттерн для URL
    url_pattern = generate_url_pattern(base_url, page_part, padding)
    print(f"🔍 Обнаружен паттерн страниц: {page_part} (padding: {padding})")
    
    for page_num in range(start_page, end_page + 1):
        # Формируем URL с номером страницы
        url = url_pattern.format(page=page_num)
        
        try:
            print(f"Скачиваю страницу {page_num}...")
            response = session.get(url, timeout=30)
            
            if response.status_code == 200:
                # Сохраняем изображение в PNG формате
                filename = f"page{page_num:04d}.png"
                filepath = os.path.join(output_dir, filename)
                
                with open(filepath, 'wb') as f:
                    f.write(response.content)
                
                print(f"✓ Страница {page_num} сохранена как {filename}")
                
            elif response.status_code == 404:
                print(f"✗ Страница {page_num} не найдена (404)")
                break  # Прерываем цикл, если страницы закончились
                
            else:
                print(f"✗ Ошибка при скачивании страницы {page_num}: {response.status_code}")
                
        except requests.RequestException as e:
            print(f"✗ Ошибка запроса для страницы {page_num}: {e}")
            continue
    
    print(f"Завершено. Страницы сохранены в директории: {output_dir}")

if __name__ == "__main__":
    # ===== НАСТРОЙКИ ИЗ .env ФАЙЛА =====
    base_url = os.getenv('BASE_URL')
    start_page = int(os.getenv('START_PAGE', 1))
    end_page = int(os.getenv('END_PAGE', 50))
    output_dir = os.getenv('OUTPUT_DIR', 'pages')
    
    # Проверка обязательных параметров
    if not base_url:
        print("❌ Ошибка: BASE_URL не указан в .env файле")
        exit(1)
    
    # ====================
    
    download_book_pages(base_url, start_page=start_page, end_page=end_page, output_dir=output_dir)