#!/usr/bin/env python3
"""
Скрипт для преобразования изображений страниц в единый PDF файл
"""

import os
import sys
from pathlib import Path
from PIL import Image
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

def convert_images_to_pdf():
    """Преобразует все изображения в директории в один PDF файл"""
    
    output_dir = os.getenv('OUTPUT_DIR', 'pages')
    pdf_filename = 'book.pdf'
    
    # Проверяем существование директории
    if not os.path.exists(output_dir):
        print(f"❌ Директория {output_dir} не существует")
        return False
    
    # Получаем список всех изображений
    image_files = []
    for ext in ['*.png', '*.jpg', '*.jpeg']:
        image_files.extend(Path(output_dir).glob(ext))
    
    if not image_files:
        print(f"❌ В директории {output_dir} не найдено изображений")
        return False
    
    # Сортируем файлы по имени
    image_files.sort(key=lambda x: x.name)
    
    print(f"📄 Найдено {len(image_files)} изображений")
    
    try:
        # Открываем изображения и конвертируем в PDF
        images = []
        for img_path in image_files:
            print(f"📖 Обработка: {img_path.name}")
            img = Image.open(img_path)
            
            # Конвертируем в RGB если необходимо
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            images.append(img)
        
        # Сохраняем как PDF
        if images:
            images[0].save(
                pdf_filename,
                "PDF",
                resolution=100.0,
                save_all=True,
                append_images=images[1:]
            )
            
            # Закрываем все изображения
            for img in images:
                img.close()
            
            print(f"✅ PDF файл создан: {pdf_filename}")
            print(f"📊 Размер файла: {os.path.getsize(pdf_filename) / 1024 / 1024:.2f} MB")
            return True
            
    except Exception as e:
        print(f"❌ Ошибка при создании PDF: {e}")
        return False

def main():
    print("🔄 Преобразование изображений в PDF...")
    
    if convert_images_to_pdf():
        print("🎉 Готово! PDF файл создан успешно")
    else:
        print("💥 Не удалось создать PDF файл")
        sys.exit(1)

if __name__ == "__main__":
    main()