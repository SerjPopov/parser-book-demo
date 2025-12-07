# Book Pages Manager

Утилита для скачивания страниц книг с сайта history-lib.ru и преобразования их в PDF.

## Установка

1. Установите зависимости:
```bash
pip install -r requirements.txt
```

2. Настройте `.env` файл (уже создан):

```env
# Многострочная CURL команда (вставьте как есть из браузера)
CURL_COMMAND=curl 'https://history-lib.ru/cache/medialib2/6be597b1e3b60bcf/files/assets/common/page-html5-substrates/page0008_2.jpg?uni=df5dbea62205c096058c7dcebb3b6a70' \
  -H 'Accept: image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8' \
  -H 'Accept-Language: ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7' \
  -H 'Cache-Control: no-cache' \
  -H 'Connection: keep-alive' \
  -b '0033cc8b45ae3cd2943b785b5264dd80=3v7hcnkkrdb084dii7aqigkm86; plg_system_webauth=1' \
  -H 'Pragma: no-cache' \
  -H 'Referer: https://history-lib.ru/cache/medialib2/6be597b1e3b60bcf/book.html' \
  -H 'Sec-Fetch-Dest: image' \
  -H 'Sec-Fetch-Mode: no-cors' \
  -H 'Sec-Fetch-Site: same-origin' \
  -H 'User-Agent: Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36' \
  -H 'sec-ch-ua: "Google Chrome";v="143", "Chromium";v="143", "Not A(Brand";v="24"' \
  -H 'sec-ch-ua-mobile: ?0' \
  -H 'sec-ch-ua-platform: "Linux"'

# Диапазон страниц для скачивания
START_PAGE=1
END_PAGE=50

# Директория для сохранения
OUTPUT_DIR=pages
```

**Как получить CURL команду:**
1. Откройте книгу в браузере
2. Нажмите F12 → вкладка Network
3. Найдите запрос к изображению страницы
4. Правой кнопкой → Copy → Copy as cURL
5. Вставьте всю команду в .env файл (вместе с `\` в конце строк)

## Использование

Запустите главный скрипт с нужной командой:

```bash
# Скачать страницы
python main.py загрузка

# Очистить директорию со страницами
python main.py очистка

# Преобразовать изображения в PDF
python main.py pdf

# Показать справку
python main.py помощь
```

## Доступные команды

- **загрузка** - Скачать страницы книги из настроенного URL
- **очистка** - Удалить все скачанные страницы
- **pdf** - Преобразовать изображения в единый PDF файл
- **помощь** - Показать справку

## Пример рабочего процесса

1. Настройте `.env` файл с URL книги
2. Скачайте страницы: `python main.py загрузка`
3. Преобразуйте в PDF: `python main.py pdf`
4. Готово! Файл `book.pdf` создан в текущей директории

## Функции

- **Автоопределение паттерна**: из любого URL страницы определяет формат нумерации
- **Сохранение в PNG**: оригинальное качество без сжатия
- **Преобразование в PDF**: объединение всех страниц в один файл
- **Обработка ошибок**: пропускает недоступные страницы
- **Удобный интерфейс**: простые команды на русском языке

## Структура проекта

```
├── main.py              # Главный скрипт управления
├── download_pages.py    # Скачивание страниц
├── convert_to_pdf.py    # Преобразование в PDF
├── requirements.txt     # Зависимости
├── .env                 # Настройки
└── README.md           # Документация
```