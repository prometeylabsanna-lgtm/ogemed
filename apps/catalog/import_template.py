"""XLSX-шаблон для клієнта: заголовки, 3 приклади, інструкція, довідник."""

from __future__ import annotations

from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

from apps.catalog.import_columns import (
    COLUMNS,
    KEY_TO_HEADER,
    SHEET_INSTRUCTIONS,
    SHEET_PRODUCTS,
    SHEET_REFERENCE,
)
from apps.catalog.models import Attribute, Brand, Category

HEADER_FILL = PatternFill("solid", fgColor="1F3A2E")
HEADER_FONT = Font(bold=True, color="FFFFFF")
EXAMPLE_FILL = PatternFill("solid", fgColor="F4F0E8")
WRAP = Alignment(wrap_text=True, vertical="top")
THIN = Border(
    left=Side(style="thin", color="D9D1C3"),
    right=Side(style="thin", color="D9D1C3"),
    top=Side(style="thin", color="D9D1C3"),
    bottom=Side(style="thin", color="D9D1C3"),
)

EXAMPLE_ROWS = [
    {
        "sku": "PHARM-SERUM-30",
        "name_uk": "Пептидна сироватка Bioactive",
        "name_ru": "Пептидная сыворотка Bioactive",
        "name_en": "Bioactive Peptide Serum",
        "short_description_uk": "Концентрат пептидів для пружності шкіри.",
        "short_description_ru": "Концентрат пептидов для упругости кожи.",
        "short_description_en": "Peptide concentrate for skin firmness.",
        "description_uk": "Сироватка з пептидами для щоденного догляду. Нанести кілька крапель на чисту шкіру обличчя вранці та ввечері.",
        "description_ru": "Сыворотка с пептидами для ежедневного ухода. Нанести несколько капель на чистую кожу лица утром и вечером.",
        "description_en": "A daily peptide serum. Apply a few drops to clean skin in the morning and evening.",
        "seo_title_uk": "Пептидна сироватка Bioactive | OGEMED",
        "seo_title_ru": "Пептидная сыворотка Bioactive | OGEMED",
        "seo_title_en": "Bioactive Peptide Serum | OGEMED",
        "seo_description_uk": "Концентрат пептидів для пружності шкіри, 30 мл, бренд Pharmely.",
        "seo_description_ru": "Концентрат пептидов для упругости кожи, 30 мл, бренд Pharmely.",
        "seo_description_en": "Peptide concentrate for skin firmness, 30 ml, Pharmely.",
        "brand": "Pharmely",
        "category": "Доглядова косметика",
        "price": "1840",
        "old_price": "2100",
        "wholesale_price": "",
        "stock": "20",
        "availability": "В наявності",
        "barcode": "4820000000001",
        "status": "Активний",
        "attributes": "Обʼєм: 30 мл; Тип шкіри: Нормальна",
        "photos": "PHARM-SERUM-30.jpg, PHARM-SERUM-30_2.jpg",
    },
    {
        "sku": "PHARM-PEEL-50",
        "name_uk": "Кислотний пілінг мʼякий",
        "name_ru": "Кислотный пилинг мягкий",
        "name_en": "Gentle Acid Peel",
        "short_description_uk": "Делікатне оновлення без роздратування.",
        "short_description_ru": "Деликатное обновление без раздражения.",
        "short_description_en": "Gentle renewal without irritation.",
        "description_uk": "Пілінг із кислотами для вечірнього догляду. Використовувати 1–2 рази на тиждень.",
        "description_ru": "Пилинг с кислотами для вечернего ухода. Использовать 1–2 раза в неделю.",
        "description_en": "An evening acid peel. Use 1–2 times a week.",
        "seo_title_uk": "Кислотний пілінг мʼякий | OGEMED",
        "seo_title_ru": "Кислотный пилинг мягкий | OGEMED",
        "seo_title_en": "Gentle Acid Peel | OGEMED",
        "seo_description_uk": "Делікатне оновлення без роздратування, 50 мл.",
        "seo_description_ru": "Деликатное обновление без раздражения, 50 мл.",
        "seo_description_en": "Gentle renewal without irritation, 50 ml.",
        "brand": "Pharmely",
        "category": "Пілінги",
        "price": "1560",
        "old_price": "",
        "wholesale_price": "",
        "stock": "8",
        "availability": "В наявності",
        "barcode": "4820000000002",
        "status": "Активний",
        "attributes": "Обʼєм: 50 мл; Тип шкіри: Комбінована",
        "photos": "https://example.com/photos/PHARM-PEEL-50.jpg",
    },
    {
        "sku": "PHARM-MASK-75",
        "name_uk": "Відновлювальна маска",
        "name_ru": "Восстанавливающая маска",
        "name_en": "Repairing Mask",
        "short_description_uk": "Маска для шкіри після пілінгу.",
        "short_description_ru": "Маска для кожи после пилинга.",
        "short_description_en": "A mask for skin after peeling.",
        "description_uk": "Нанести тонким шаром на 15 хвилин, змити теплою водою.",
        "description_ru": "Нанести тонким слоем на 15 минут, смыть тёплой водой.",
        "description_en": "Apply a thin layer for 15 minutes, then rinse with warm water.",
        "seo_title_uk": "Відновлювальна маска | OGEMED",
        "seo_title_ru": "Восстанавливающая маска | OGEMED",
        "seo_title_en": "Repairing Mask | OGEMED",
        "seo_description_uk": "Маска для шкіри після пілінгу, 75 мл.",
        "seo_description_ru": "Маска для кожи после пилинга, 75 мл.",
        "seo_description_en": "A mask for skin after peeling, 75 ml.",
        "brand": "Pharmely",
        "category": "Маски",
        "price": "980",
        "old_price": "",
        "wholesale_price": "720",
        "stock": "0",
        "availability": "Під замовлення",
        "barcode": "",
        "status": "Активний",
        "attributes": "Обʼєм: 75 мл; Тип шкіри: Суха",
        "photos": "PHARM-MASK-75.jpg",
    },
]


def _style_header(sheet, width_map: dict[int, int]) -> None:
    sheet.freeze_panes = "A2"
    sheet.row_dimensions[1].height = 28
    for index, (header, _, _) in enumerate(COLUMNS, start=1):
        cell = sheet.cell(1, index, header)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(wrap_text=True, vertical="center")
        cell.border = THIN
        sheet.column_dimensions[get_column_letter(index)].width = width_map.get(index, 28)


def _write_examples(sheet) -> None:
    for row_number, data in enumerate(EXAMPLE_ROWS, start=2):
        sheet.row_dimensions[row_number].height = 48
        for col, (_, key, _) in enumerate(COLUMNS, start=1):
            cell = sheet.cell(row_number, col, data.get(key, ""))
            cell.fill = EXAMPLE_FILL
            cell.alignment = WRAP
            cell.border = THIN


def _write_instructions(sheet) -> None:
    lines = [
        "Як заповнити файл і додати товари",
        "",
        "1. Цей файл — шаблон. Три бежеві рядки на аркуші «Товари» — приклади. Замініть їх своїми товарами або залиште й додайте нові рядки знизу.",
        "2. Віддайте цей файл ШІ (ChatGPT тощо) разом зі своїм списком товарів. Попросіть: не змінювати перший рядок (заголовки); не вигадувати бренди чи категорії поза аркушем «Довідник»; обовʼязково заповнити всі три мови — українську, російську й англійську — для назви, короткого й повного опису та SEO title / SEO description. Якщо англійського тексту немає, ШІ має перекласти з української. Сайт сам нічого не перекладає.",
        "3. Артикул (SKU) має бути унікальним. Якщо такий SKU уже є на сайті, рядок оновить цей товар. Порожня клітинка під час оновлення не затирає те, що вже вказано вручну в адмінці (ціну, опис тощо).",
        "4. Для кожної мови є окремі колонки (назва, короткий опис, опис, SEO title, SEO description). Окремих колонок «склад» чи «застосування» немає: застосування можна вказати в описі або в «Характеристиках» (наприклад «Застосування: Для домашнього догляду»).",
        "5. Ціна — роздрібна ціна на вітрині. «Оптова ціна» — окремо, вона не замінює роздрібну.",
        "6. Фото можна вказати як посилання (https://...) або як імена файлів. Якщо це імена файлів — завантажте ZIP-архів разом із таблицею. Імена: SKU.jpg, SKU_2.jpg, SKU_3.jpg.",
        "7. Збережіть файл як Excel (.xlsx). У адмінці натисніть «Масове додавання товарів», прикріпіть таблицю (і за потреби ZIP із фото), перегляньте перевірку й підтвердіть запис.",
        "8. Ручне додавання й зміна товару в адмінці залишаються. Цей імпорт їх не прибирає.",
        "",
        "Колонки аркуша «Товари»:",
    ]
    sheet.column_dimensions["A"].width = 36
    sheet.column_dimensions["B"].width = 90
    title = sheet.cell(1, 1, lines[0])
    title.font = Font(bold=True, size=14)
    row = 3
    for line in lines[2:]:
        sheet.cell(row, 1, line).alignment = WRAP
        sheet.merge_cells(start_row=row, start_column=1, end_row=row, end_column=2)
        sheet.row_dimensions[row].height = 36 if len(line) > 80 else 20
        row += 1
    row += 1
    sheet.cell(row, 1, "Колонка").font = Font(bold=True)
    sheet.cell(row, 2, "Що писати").font = Font(bold=True)
    row += 1
    for header, _, help_text in COLUMNS:
        sheet.cell(row, 1, header)
        sheet.cell(row, 2, help_text).alignment = WRAP
        sheet.row_dimensions[row].height = 32
        row += 1


def _write_reference(sheet) -> None:
    brands = list(Brand.objects.order_by("sort_order", "name_uk"))
    categories = list(Category.objects.filter(is_active=True).order_by("sort_order", "name_uk"))
    attributes = list(
        Attribute.objects.prefetch_related("values").order_by("sort_order", "name_uk")
    )
    sheet.column_dimensions["A"].width = 28
    sheet.column_dimensions["B"].width = 40
    sheet.column_dimensions["C"].width = 28
    sheet.column_dimensions["D"].width = 50
    headers = [
        (1, "Бренди (пишіть точно так)"),
        (2, "Категорії (пишіть точно так)"),
        (3, "Характеристика"),
        (4, "Можливі значення"),
    ]
    for col, title in headers:
        cell = sheet.cell(1, col, title)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = WRAP
    for index, brand in enumerate(brands, start=2):
        sheet.cell(index, 1, brand.name_uk or brand.slug)
    if not brands:
        sheet.cell(2, 1, "Поки немає брендів — додайте їх у адмінці, потім завантажте шаблон знову.")
    for index, category in enumerate(categories, start=2):
        sheet.cell(index, 2, category.name_uk or category.slug)
    if not categories:
        sheet.cell(2, 2, "Поки немає категорій — додайте їх у адмінці, потім завантажте шаблон знову.")
    row = 2
    if not attributes:
        sheet.cell(2, 3, "Характеристики ще не заведені в адмінці.")
    for attr in attributes:
        values = ", ".join(v.name_uk or v.slug for v in attr.values.all())
        sheet.cell(row, 3, attr.name_uk or attr.slug)
        sheet.cell(row, 4, values).alignment = WRAP
        row += 1
    # Allowed simple lists at the bottom
    start = max(row + 2, 8)
    sheet.cell(start, 1, "Наявність (дозволені значення)").font = Font(bold=True)
    sheet.cell(start + 1, 1, "В наявності")
    sheet.cell(start + 2, 1, "Під замовлення")
    sheet.cell(start + 3, 1, "Немає в наявності")
    sheet.cell(start, 2, "Статус (дозволені значення)").font = Font(bold=True)
    sheet.cell(start + 1, 2, "Активний")
    sheet.cell(start + 2, 2, "Неактивний")


def build_template_xlsx() -> bytes:
    workbook = Workbook()
    products = workbook.active
    products.title = SHEET_PRODUCTS
    widths = {1: 20, 12: 16, 13: 14, 16: 12, 17: 22, 19: 14, 20: 40, 21: 40}
    _style_header(products, widths)
    _write_examples(products)
    last_col = get_column_letter(len(COLUMNS))
    products.auto_filter.ref = f"A1:{last_col}1"

    instructions = workbook.create_sheet(SHEET_INSTRUCTIONS)
    _write_instructions(instructions)
    reference = workbook.create_sheet(SHEET_REFERENCE)
    _write_reference(reference)

    stream = BytesIO()
    workbook.save(stream)
    return stream.getvalue()
