"""Канонічні колонки шаблону масового додавання товарів."""

from __future__ import annotations

# (заголовок у шаблоні, внутрішній ключ, коротке пояснення для аркуша «Інструкція»)
COLUMNS: list[tuple[str, str, str]] = [
    ("Артикул (SKU)", "sku", "Обовʼязково. Унікальний код товару. Якщо такий SKU уже є — рядок оновить цей товар, а не створить дубль."),
    ("Назва українською", "name_uk", "Обовʼязково для нового товару."),
    ("Назва російською", "name_ru", "Заповніть російською. Сайт сам не перекладає."),
    ("Назва англійською", "name_en", "Заповніть англійською (ШІ може перекласти з української). Сайт сам не перекладає."),
    ("Короткий опис українською", "short_description_uk", "Короткий текст для картки товару."),
    ("Короткий опис російською", "short_description_ru", "Короткий текст російською."),
    ("Короткий опис англійською", "short_description_en", "Короткий текст англійською."),
    ("Опис українською", "description_uk", "Повний опис на сторінці товару."),
    ("Опис російською", "description_ru", "Повний опис російською. Заповніть усі три мови."),
    ("Опис англійською", "description_en", "Повний опис англійською. Сайт сам не перекладає — цю колонку треба заповнити."),
    ("SEO title українською", "seo_title_uk", "Заголовок вкладки браузера / пошуку. Не обовʼязково, але бажано всіма трьома мовами."),
    ("SEO title російською", "seo_title_ru", ""),
    ("SEO title англійською", "seo_title_en", ""),
    ("SEO description українською", "seo_description_uk", "Короткий текст для пошуку (до ~300 символів). Не обовʼязково, бажано всіма трьома мовами."),
    ("SEO description російською", "seo_description_ru", ""),
    ("SEO description англійською", "seo_description_en", ""),
    ("Бренд", "brand", "Точна назва з аркуша «Довідник»."),
    ("Категорія", "category", "Точна назва з аркуша «Довідник»."),
    ("Ціна", "price", "Роздрібна ціна на сайті, у гривнях. Наприклад 1840 або 1840,00."),
    ("Стара ціна", "old_price", "Ціна до знижки. Порожньо — без перекресленої ціни."),
    ("Оптова ціна", "wholesale_price", "Не обовʼязково. Не підміняє роздрібну ціну."),
    ("Залишок", "stock", "Кількість на складі, ціле число."),
    ("Наявність", "availability", "Один із варіантів: В наявності / Під замовлення / Немає в наявності."),
    ("Штрихкод", "barcode", "Не обовʼязково."),
    ("Статус", "status", "Активний (показувати на сайті) або Неактивний (сховати)."),
    ("Характеристики", "attributes", "Через крапку з комою, у форматі «Назва: значення». Наприклад: Обʼєм: 30 мл; Тип шкіри: суха. Назви беріть з аркуша «Довідник»."),
    ("Фото", "photos", "Через кому: посилання https://... або імена файлів із ZIP (наприклад ABC123.jpg, ABC123_2.jpg). Перше фото — головне."),
]

HEADER_TO_KEY = {header: key for header, key, _ in COLUMNS}
KEY_TO_HEADER = {key: header for header, key, _ in COLUMNS}

# Нормалізовані синоніми заголовків (після lower/trim), якщо ШІ трохи змінить назву колонки.
ALIASES: dict[str, str] = {
    "sku": "sku",
    "артикул": "sku",
    "артикул (sku)": "sku",
    "код": "sku",
    "код товара": "sku",
    "vendor_code": "sku",
    "назва українською": "name_uk",
    "назва укр": "name_uk",
    "название укр": "name_uk",
    "name_uk": "name_uk",
    "назва російською": "name_ru",
    "название": "name_ru",
    "name_ru": "name_ru",
    "назва англійською": "name_en",
    "name": "name_en",
    "name_en": "name_en",
    "english name": "name_en",
    "короткий опис українською": "short_description_uk",
    "короткий опис російською": "short_description_ru",
    "короткий опис англійською": "short_description_en",
    "опис українською": "description_uk",
    "описание": "description_ru",
    "опис російською": "description_ru",
    "опис англійською": "description_en",
    "description": "description_en",
    "seo title українською": "seo_title_uk",
    "seo_title_uk": "seo_title_uk",
    "seo title російською": "seo_title_ru",
    "seo_title_ru": "seo_title_ru",
    "seo title англійською": "seo_title_en",
    "seo_title_en": "seo_title_en",
    "seo title": "seo_title_en",
    "seo description українською": "seo_description_uk",
    "seo_description_uk": "seo_description_uk",
    "seo description російською": "seo_description_ru",
    "seo_description_ru": "seo_description_ru",
    "seo description англійською": "seo_description_en",
    "seo_description_en": "seo_description_en",
    "seo description": "seo_description_en",
    "meta title": "seo_title_en",
    "meta description": "seo_description_en",
    "бренд": "brand",
    "brand": "brand",
    "категорія": "category",
    "категория": "category",
    "category": "category",
    "ціна": "price",
    "цена": "price",
    "price": "price",
    "стара ціна": "old_price",
    "старая цена": "old_price",
    "old_price": "old_price",
    "оптова ціна": "wholesale_price",
    "оптовая цена": "wholesale_price",
    "залишок": "stock",
    "остаток": "stock",
    "stock": "stock",
    "наявність": "availability",
    "наличие": "availability",
    "штрихкод": "barcode",
    "штрих-код": "barcode",
    "barcode": "barcode",
    "статус": "status",
    "характеристики": "attributes",
    "фото": "photos",
    "фотографії": "photos",
    "изображения": "photos",
    "images": "photos",
}

AVAILABILITY_MAP = {
    "в наявності": "in_stock",
    "в наличии": "in_stock",
    "in_stock": "in_stock",
    "in stock": "in_stock",
    "під замовлення": "on_order",
    "под заказ": "on_order",
    "on_order": "on_order",
    "немає в наявності": "out_of_stock",
    "нет в наличии": "out_of_stock",
    "out_of_stock": "out_of_stock",
}

STATUS_MAP = {
    "активний": "active",
    "активный": "active",
    "active": "active",
    "неактивний": "inactive",
    "неактивный": "inactive",
    "inactive": "inactive",
}

SHEET_PRODUCTS = "Товари"
SHEET_INSTRUCTIONS = "Інструкція"
SHEET_REFERENCE = "Довідник"


def normalize_header(value: str) -> str:
    text = (value or "").replace("\ufeff", "").strip().lower()
    text = text.replace("-", " ").replace("_", " ")
    text = " ".join(text.split())
    return text
