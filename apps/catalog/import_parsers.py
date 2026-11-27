"""Розбір XLSX/CSV у канонічні рядки. Без звернень до БД."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any, BinaryIO, Iterable

from apps.catalog.import_columns import (
    ALIASES,
    COLUMNS,
    HEADER_TO_KEY,
    normalize_header,
)

MAX_ROWS = 5000


class ParseError(Exception):
    def __init__(self, message: str, hint: str = ""):
        super().__init__(message)
        self.message = message
        self.hint = hint


def _cell_text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, float):
        if value.is_integer():
            return str(int(value))
        return format(value, "g")
    return str(value).strip()


def parse_money(value: str) -> Decimal | None:
    text = (value or "").strip()
    if not text:
        return None
    text = text.replace(" ", "").replace("\u00a0", "").replace("₴", "")
    text = text.replace(",", ".")
    try:
        amount = Decimal(text)
    except InvalidOperation as exc:
        raise ParseError(
            f"Некоректна ціна «{value}»",
            "Вкажіть число, наприклад 1840 або 1840,00.",
        ) from exc
    if amount < 0:
        raise ParseError("Ціна не може бути відʼємною", "Приберіть мінус.")
    return amount.quantize(Decimal("0.01"))


def parse_stock(value: str) -> int | None:
    text = (value or "").strip()
    if not text:
        return None
    text = text.replace(" ", "").replace("\u00a0", "")
    if text.endswith(".0"):
        text = text[:-2]
    try:
        number = int(text)
    except ValueError as exc:
        raise ParseError(
            f"Некоректний залишок «{value}»",
            "Вкажіть ціле число, наприклад 20.",
        ) from exc
    if number < 0:
        raise ParseError("Залишок не може бути відʼємним", "Вкажіть 0 або більше.")
    return number


def _map_headers(raw_headers: list[str]) -> dict[int, str]:
    mapping: dict[int, str] = {}
    seen: set[str] = set()
    for index, header in enumerate(raw_headers):
        if not header:
            continue
        key = HEADER_TO_KEY.get(header) or ALIASES.get(normalize_header(header))
        if not key:
            continue
        if key in seen:
            continue
        seen.add(key)
        mapping[index] = key
    return mapping


def _rows_from_xlsx(stream: BinaryIO) -> tuple[list[str], list[list[str]]]:
    from openpyxl import load_workbook

    workbook = load_workbook(stream, read_only=True, data_only=True)
    sheet = workbook[workbook.sheetnames[0]]
    if "Товари" in workbook.sheetnames:
        sheet = workbook["Товари"]
    rows_iter = sheet.iter_rows(values_only=True)
    try:
        first = next(rows_iter)
    except StopIteration as exc:
        raise ParseError("Файл порожній", "Завантажте шаблон і заповніть аркуш «Товари».") from exc
    headers = [_cell_text(cell) for cell in first]
    data: list[list[str]] = []
    for raw in rows_iter:
        data.append([_cell_text(cell) for cell in raw])
        if len(data) > MAX_ROWS:
            raise ParseError(
                f"У файлі більше ніж {MAX_ROWS} рядків",
                "Розділіть каталог на кілька файлів.",
            )
    workbook.close()
    return headers, data


def _rows_from_csv(stream: BinaryIO) -> tuple[list[str], list[list[str]]]:
    import csv
    import io

    raw = stream.read()
    if isinstance(raw, bytes):
        text = raw.decode("utf-8-sig", errors="replace")
    else:
        text = raw
    reader = csv.reader(io.StringIO(text))
    try:
        headers = [_cell_text(cell) for cell in next(reader)]
    except StopIteration as exc:
        raise ParseError("Файл порожній", "Завантажте шаблон і заповніть його.") from exc
    data = []
    for raw_row in reader:
        data.append([_cell_text(cell) for cell in raw_row])
        if len(data) > MAX_ROWS:
            raise ParseError(
                f"У файлі більше ніж {MAX_ROWS} рядків",
                "Розділіть каталог на кілька файлів.",
            )
    return headers, data


def parse_product_file(stream: BinaryIO, filename: str) -> list[dict[str, Any]]:
    name = (filename or "").lower()
    if name.endswith(".csv"):
        headers, data = _rows_from_csv(stream)
    elif name.endswith(".xlsx") or name.endswith(".xlsm"):
        headers, data = _rows_from_xlsx(stream)
    else:
        raise ParseError(
            "Підтримуються лише файли Excel (.xlsx) або CSV",
            "Завантажте шаблон і збережіть його як Excel.",
        )

    index_to_key = _map_headers(headers)
    if "sku" not in index_to_key.values():
        raise ParseError(
            "Немає колонки «Артикул (SKU)»",
            "Не змінюйте перший рядок шаблону. Завантажте шаблон ще раз, якщо заголовки збились.",
        )

    rows: list[dict[str, Any]] = []
    seen_sku: dict[str, int] = {}
    for offset, values in enumerate(data, start=2):
        payload = {key: "" for _, key, _ in COLUMNS}
        for index, key in index_to_key.items():
            if index < len(values):
                payload[key] = values[index]
        if not any(str(v).strip() for v in payload.values()):
            continue
        sku = str(payload.get("sku") or "").strip()
        errors: list[dict[str, str]] = []
        if not sku:
            errors.append(
                {
                    "message": "Немає артикула (SKU)",
                    "hint": "Кожен рядок повинен мати унікальний SKU.",
                }
            )
        elif sku in seen_sku:
            errors.append(
                {
                    "message": f"SKU «{sku}» повторяється у файлі (ще в рядку {seen_sku[sku]})",
                    "hint": "Залиште один рядок на один артикул.",
                }
            )
        else:
            seen_sku[sku] = offset
        payload["sku"] = sku
        payload["_row"] = offset
        payload["_errors"] = errors
        rows.append(payload)
    if not rows:
        raise ParseError(
            "Немає рядків із товарами",
            "Заповніть аркуш «Товари» під заголовками. Три приклади в шаблоні можна замінити своїми даними.",
        )
    return rows
