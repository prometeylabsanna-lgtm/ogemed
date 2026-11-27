"""Перевірка й запис товарів з таблиці: preview, потім upsert за SKU."""

from __future__ import annotations

import re
import zipfile
from dataclasses import dataclass, field
from decimal import Decimal
from io import BytesIO
from pathlib import Path, PurePosixPath
from typing import Any
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from django.core.files.base import ContentFile
from django.db import transaction
from django.db.models import Q
from django.utils.text import slugify

from apps.catalog.import_columns import AVAILABILITY_MAP, STATUS_MAP
from apps.catalog.import_parsers import ParseError, parse_money, parse_stock
from apps.catalog.models import (
    Attribute,
    AttributeValue,
    Availability,
    Brand,
    Category,
    Product,
    ProductImage,
)
from apps.core.admin_slug import unique_slug

PHOTO_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp"}
MAX_PHOTO_BYTES = 15 * 1024 * 1024
URL_TIMEOUT = 15


@dataclass
class RowIssue:
    message: str
    hint: str = ""
    level: str = "error"


@dataclass
class RowPreview:
    row_number: int
    sku: str
    name: str
    action: str  # new / update / error
    issues: list[RowIssue] = field(default_factory=list)
    payload: dict[str, Any] = field(default_factory=dict)


@dataclass
class ImportReport:
    created: int = 0
    updated: int = 0
    errors: int = 0
    rows: list[RowPreview] = field(default_factory=list)
    file_error: str = ""
    file_hint: str = ""

    @property
    def ok_count(self) -> int:
        return self.created + self.updated


def _norm(value: str) -> str:
    return " ".join((value or "").strip().casefold().split())


def _lookup_brand(name: str) -> Brand | None:
    text = (name or "").strip()
    if not text:
        return None
    slug = slugify(text)
    qs = Brand.objects.all()
    brand = qs.filter(
        Q(name_uk__iexact=text) | Q(name_ru__iexact=text) | Q(name_en__iexact=text)
    ).first()
    if brand:
        return brand
    if slug:
        return qs.filter(slug=slug).first()
    return None


def _lookup_category(name: str) -> Category | None:
    text = (name or "").strip()
    if not text:
        return None
    slug = slugify(text)
    qs = Category.objects.all()
    category = qs.filter(is_active=True).filter(
        Q(name_uk__iexact=text) | Q(name_ru__iexact=text) | Q(name_en__iexact=text)
    ).first()
    if category:
        return category
    if slug:
        category = qs.filter(is_active=True, slug=slug).first()
        if category:
            return category
    return qs.filter(
        Q(name_uk__iexact=text) | Q(name_ru__iexact=text) | Q(name_en__iexact=text)
    ).first()


def _parse_attributes(raw: str) -> tuple[list[AttributeValue], list[RowIssue]]:
    issues: list[RowIssue] = []
    values: list[AttributeValue] = []
    if not (raw or "").strip():
        return values, issues
    chunks = [part.strip() for part in re.split(r"[;\n]+", raw) if part.strip()]
    for chunk in chunks:
        if ":" not in chunk:
            issues.append(
                RowIssue(
                    f"Характеристику «{chunk}» не зрозуміло",
                    "Пишіть у форматі «Назва: значення», наприклад «Обʼєм: 30 мл».",
                )
            )
            continue
        attr_name, value_name = chunk.split(":", 1)
        attr_name, value_name = attr_name.strip(), value_name.strip()
        if not attr_name or not value_name:
            issues.append(
                RowIssue(
                    f"Неповна характеристика «{chunk}»",
                    "Вкажіть і назву, і значення.",
                )
            )
            continue
        attribute = Attribute.objects.filter(
            Q(name_uk__iexact=attr_name)
            | Q(name_ru__iexact=attr_name)
            | Q(name_en__iexact=attr_name)
            | Q(slug=slugify(attr_name))
        ).first()
        if attribute is None:
            issues.append(
                RowIssue(
                    f"Характеристики «{attr_name}» немає в довіднику",
                    "Відкрийте аркуш «Довідник» і візьміть точну назву, або заведіть характеристику в адмінці.",
                )
            )
            continue
        value = attribute.values.filter(
            Q(name_uk__iexact=value_name)
            | Q(name_ru__iexact=value_name)
            | Q(name_en__iexact=value_name)
        ).first()
        if value is None:
            value = AttributeValue(
                attribute=attribute,
                name_uk=value_name,
                slug=unique_slug(AttributeValue, value_name, scope_filter={"attribute": attribute}),
            )
            # not saved yet — stash for persist
            value._import_unsaved = True  # type: ignore[attr-defined]
        values.append(value)
    return values, issues


def _split_photos(raw: str) -> list[str]:
    if not raw.strip():
        return []
    parts = re.split(r"[,;\n]+", raw)
    return [part.strip() for part in parts if part.strip()]


def index_zip_photos(zip_bytes: bytes | None) -> dict[str, bytes]:
    if not zip_bytes:
        return {}
    indexed: dict[str, bytes] = {}
    with zipfile.ZipFile(BytesIO(zip_bytes)) as archive:
        for info in archive.infolist():
            if info.is_dir():
                continue
            name = PurePosixPath(info.filename).name
            suffix = Path(name).suffix.lower()
            if suffix not in PHOTO_SUFFIXES:
                continue
            if info.file_size > MAX_PHOTO_BYTES:
                continue
            indexed[name] = archive.read(info)
            indexed[name.lower()] = indexed[name]
    return indexed


def _is_url(value: str) -> bool:
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def _download_image(url: str) -> bytes:
    request = Request(url, headers={"User-Agent": "OGEMED-import/1.0"})
    with urlopen(request, timeout=URL_TIMEOUT) as response:  # noqa: S310 — http/https already checked
        length = response.headers.get("Content-Length")
        if length and int(length) > MAX_PHOTO_BYTES:
            raise ParseError("Фото занадто велике", "Максимум 15 МБ на файл.")
        data = response.read(MAX_PHOTO_BYTES + 1)
    if len(data) > MAX_PHOTO_BYTES:
        raise ParseError("Фото занадто велике", "Максимум 15 МБ на файл.")
    return data


def _find_zip_photo(sku: str, filename: str, zip_index: dict[str, bytes]) -> bytes | None:
    direct = zip_index.get(filename) or zip_index.get(filename.lower())
    if direct:
        return direct
    # SKU.jpg / sku_2.png
    stem = Path(filename).stem
    if stem.lower() == sku.lower() or stem.lower().startswith(sku.lower() + "_") or stem.lower().startswith(sku.lower() + "-"):
        for key, data in zip_index.items():
            if Path(key).name.lower() == filename.lower():
                return data
    return zip_index.get(filename.lower())


def validate_rows(
    raw_rows: list[dict[str, Any]],
    *,
    zip_index: dict[str, bytes] | None = None,
) -> ImportReport:
    zip_index = zip_index or {}
    existing = {
        product.sku: product
        for product in Product.objects.filter(sku__in=[row["sku"] for row in raw_rows if row.get("sku")])
    }
    report = ImportReport()
    for raw in raw_rows:
        preview = _validate_one(raw, existing.get(raw.get("sku") or ""), zip_index)
        report.rows.append(preview)
        if preview.action == "new":
            report.created += 1
        elif preview.action == "update":
            report.updated += 1
        else:
            report.errors += 1
    return report


def _validate_one(raw: dict[str, Any], existing: Product | None, zip_index: dict[str, bytes]) -> RowPreview:
    issues = [RowIssue(err["message"], err.get("hint", "")) for err in raw.get("_errors") or []]
    sku = raw.get("sku") or ""
    payload: dict[str, Any] = {"sku": sku}
    name = raw.get("name_uk") or raw.get("name_en") or raw.get("name_ru") or sku

    def add(message: str, hint: str = "") -> None:
        issues.append(RowIssue(message, hint))

    for key in (
        "name_uk",
        "name_ru",
        "name_en",
        "short_description_uk",
        "short_description_ru",
        "short_description_en",
        "description_uk",
        "description_ru",
        "description_en",
        "seo_title_uk",
        "seo_title_ru",
        "seo_title_en",
        "seo_description_uk",
        "seo_description_ru",
        "seo_description_en",
        "barcode",
    ):
        value = (raw.get(key) or "").strip()
        if value or not existing:
            payload[key] = value

    if existing is None and not (payload.get("name_uk") or "").strip():
        add("Немає назви українською", "Для нового товару заповніть «Назва українською».")

    brand_name = (raw.get("brand") or "").strip()
    if brand_name:
        brand = _lookup_brand(brand_name)
        if brand is None:
            add(
                f"Бренд «{brand_name}» не знайдено",
                "Візьміть точну назву з аркуша «Довідник» або спочатку додайте бренд у адмінці.",
            )
        else:
            payload["brand"] = brand
    elif existing is None:
        payload["brand"] = None

    category_name = (raw.get("category") or "").strip()
    if category_name:
        category = _lookup_category(category_name)
        if category is None:
            add(
                f"Категорію «{category_name}» не знайдено",
                "Візьміть точну назву з аркуша «Довідник».",
            )
        elif not category.is_active:
            add(
                f"Категорія «{category_name}» вимкнена",
                "Увімкніть її в адмінці або оберіть іншу з довідника.",
            )
        else:
            payload["primary_category"] = category
    elif existing is None:
        add("Немає категорії", "Для нового товару вкажіть категорію з аркуша «Довідник».")

    for field_name, raw_key in (
        ("price", "price"),
        ("old_price", "old_price"),
        ("wholesale_price", "wholesale_price"),
    ):
        text = (raw.get(raw_key) or "").strip()
        if not text:
            continue
        try:
            payload[field_name] = parse_money(text)
        except ParseError as exc:
            add(exc.message, exc.hint)

    if existing is None and "price" not in payload:
        add("Немає ціни", "Для нового товару вкажіть роздрібну ціну.")

    stock_text = (raw.get("stock") or "").strip()
    if stock_text:
        try:
            payload["stock"] = parse_stock(stock_text)
        except ParseError as exc:
            add(exc.message, exc.hint)

    availability_text = (raw.get("availability") or "").strip()
    if availability_text:
        code = AVAILABILITY_MAP.get(_norm(availability_text))
        if not code:
            add(
                f"Невідома наявність «{availability_text}»",
                "Дозволено: В наявності, Під замовлення, Немає в наявності.",
            )
        else:
            payload["availability"] = code
    elif "stock" in payload and existing is None:
        payload["availability"] = (
            Availability.IN_STOCK if payload["stock"] > 0 else Availability.OUT_OF_STOCK
        )

    status_text = (raw.get("status") or "").strip()
    if status_text:
        code = STATUS_MAP.get(_norm(status_text))
        if not code:
            add(
                f"Невідомий статус «{status_text}»",
                "Напишіть «Активний» або «Неактивний».",
            )
        else:
            payload["status"] = code
    elif existing is None:
        payload["status"] = Product.Status.ACTIVE

    attr_values, attr_issues = _parse_attributes(raw.get("attributes") or "")
    issues.extend(attr_issues)
    if raw.get("attributes", "").strip():
        payload["attribute_values"] = attr_values

    photos = _split_photos(raw.get("photos") or "")
    resolved: list[tuple[str, bytes]] = []
    for item in photos:
        try:
            if _is_url(item):
                resolved.append((Path(urlparse(item).path).name or f"{sku}.jpg", item))
            else:
                data = _find_zip_photo(sku, Path(item).name, zip_index)
                if data is None:
                    issues.append(
                        RowIssue(
                            f"Фото «{item}» не знайдено",
                            "Додайте його в ZIP (наприклад SKU.jpg) або вставте посилання https://... Товар можна записати й без цього фото.",
                            level="warning",
                        )
                    )
                else:
                    resolved.append((Path(item).name, data))
        except ParseError as exc:
            add(exc.message, exc.hint)
    if photos:
        payload["photos"] = resolved

    has_errors = any(issue.level == "error" for issue in issues)
    action = "error" if has_errors else ("update" if existing is not None else "new")
    return RowPreview(
        row_number=int(raw.get("_row") or 0),
        sku=sku,
        name=name,
        action=action,
        issues=issues,
        payload=payload,
    )


def _assign_slug(product: Product) -> None:
    if product.slug:
        return
    source = product.name_uk or product.name_en or product.sku
    product.slug = unique_slug(Product, source, max_length=160)


def _attach_photos(product: Product, photos: list[tuple[str, bytes | str]]) -> None:
    if not photos:
        return
    # Replace gallery only when the file actually listed photos
    ProductImage.objects.filter(product=product).delete()
    for index, (filename, source) in enumerate(photos):
        if isinstance(source, str) and _is_url(source):
            try:
                data = _download_image(source)
            except Exception:
                continue
        else:
            data = source  # bytes
        if not filename:
            filename = f"{product.sku}_{index + 1}.jpg"
        image = ProductImage(product=product, is_main=(index == 0), sort_order=index)
        image.alt_uk = product.name_uk
        image.alt_ru = product.name_ru
        image.alt_en = product.name_en
        image.image.save(filename, ContentFile(data), save=True)


def persist_report(report: ImportReport) -> ImportReport:
    """Записує лише рядки без помилок. Один рядок — свій savepoint."""
    created = 0
    updated = 0
    with transaction.atomic():
        for preview in report.rows:
            if preview.action == "error":
                continue
            try:
                with transaction.atomic():
                    _persist_row(preview)
                if preview.action == "new":
                    created += 1
                else:
                    updated += 1
            except Exception as exc:  # noqa: BLE001 — показати людську помилку в звіті
                preview.action = "error"
                preview.issues.append(
                    RowIssue(
                        "Не вдалося зберегти рядок",
                        "Перевірте дані цього SKU й спробуйте ще раз. Якщо помилка повторюється — напишіть нам.",
                    )
                )
                report.errors += 1
    report.created = created
    report.updated = updated
    return report


def _persist_row(preview: RowPreview) -> None:
    payload = preview.payload
    sku = payload["sku"]
    product = Product.objects.filter(sku=sku).first()
    creating = product is None
    if creating:
        product = Product(sku=sku)
    field_names = [
        "name_uk",
        "name_ru",
        "name_en",
        "short_description_uk",
        "short_description_ru",
        "short_description_en",
        "description_uk",
        "description_ru",
        "description_en",
        "seo_title_uk",
        "seo_title_ru",
        "seo_title_en",
        "seo_description_uk",
        "seo_description_ru",
        "seo_description_en",
        "barcode",
        "price",
        "old_price",
        "wholesale_price",
        "stock",
        "availability",
        "status",
    ]
    for name in field_names:
        if name in payload:
            setattr(product, name, payload[name])
    if "brand" in payload:
        product.brand = payload["brand"]
    if "primary_category" in payload:
        product.primary_category = payload["primary_category"]
    _assign_slug(product)
    product.save()
    if "primary_category" in payload and payload["primary_category"] is not None:
        product.categories.set([payload["primary_category"]])
    if "attribute_values" in payload:
        saved_values = []
        for value in payload["attribute_values"]:
            if getattr(value, "_import_unsaved", False) or not value.pk:
                value.save()
            saved_values.append(value)
        product.attribute_values.set(saved_values)
    if "photos" in payload:
        _attach_photos(product, payload["photos"])
