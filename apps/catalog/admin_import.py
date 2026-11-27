"""Адмінка: шаблон, перевірка файлу, підтвердження запису."""

from __future__ import annotations

import secrets
from io import BytesIO
from pathlib import Path

from django.conf import settings
from django.contrib import messages
from django.core.files.uploadedfile import UploadedFile
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.urls import path, reverse

from apps.catalog.import_parsers import ParseError, parse_product_file
from apps.catalog.import_service import ImportReport, index_zip_photos, persist_report, validate_rows
from apps.catalog.import_template import build_template_xlsx

IMPORT_SESSION_KEY = "ogemed_product_import_token"
MAX_XLSX_BYTES = 8 * 1024 * 1024
MAX_ZIP_BYTES = 80 * 1024 * 1024


def _staging_root() -> Path:
    root = Path(settings.BASE_DIR) / "tmp" / "product-import"
    root.mkdir(parents=True, exist_ok=True)
    return root


def _clear_token(request: HttpRequest) -> None:
    token = request.session.pop(IMPORT_SESSION_KEY, None)
    if not token:
        return
    folder = _staging_root() / token
    if folder.exists():
        for item in folder.iterdir():
            item.unlink(missing_ok=True)
        folder.rmdir()


def _read_upload(upload: UploadedFile | None, limit: int) -> bytes:
    if upload is None:
        return b""
    if upload.size and upload.size > limit:
        raise ParseError("Файл занадто великий", "Стисніть файл або розділіть таблицю.")
    data = upload.read()
    if len(data) > limit:
        raise ParseError("Файл занадто великий", "Стисніть файл або розділіть таблицю.")
    return data


def template_download_view(request: HttpRequest) -> HttpResponse:
    content = build_template_xlsx()
    response = HttpResponse(
        content,
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    response["Content-Disposition"] = 'attachment; filename="ogemed-shablon-tovariv.xlsx"'
    return response


def import_view(model_admin, request: HttpRequest) -> HttpResponse:
    report: ImportReport | None = None
    token = request.session.get(IMPORT_SESSION_KEY)
    if request.method == "POST":
        action = request.POST.get("action") or "preview"
        if action == "cancel":
            _clear_token(request)
            messages.info(request, "Імпорт скасовано. Файл не записано.")
            return redirect(reverse("admin:catalog_product_import"))
        if action == "confirm":
            return _confirm(model_admin, request)
        try:
            report = _preview(request)
        except ParseError as exc:
            report = ImportReport(file_error=exc.message, file_hint=exc.hint)
    context = {
        **model_admin.admin_site.each_context(request),
        "title": "Масове додавання товарів",
        "opts": model_admin.model._meta,
        "report": report,
        "has_preview": bool(report and not report.file_error),
        "template_url": reverse("admin:catalog_product_import_template"),
        "changelist_url": reverse("admin:catalog_product_changelist"),
    }
    return render(request, "admin/catalog/product/import.html", context)


def _preview(request: HttpRequest) -> ImportReport:
    table = request.FILES.get("table")
    if table is None:
        raise ParseError("Додайте файл таблиці", "Оберіть заповнений шаблон .xlsx.")
    table_bytes = _read_upload(table, MAX_XLSX_BYTES)
    zip_file = request.FILES.get("photos_zip")
    zip_bytes = _read_upload(zip_file, MAX_ZIP_BYTES) if zip_file else b""
    rows = parse_product_file(BytesIO(table_bytes), table.name)
    zip_index = index_zip_photos(zip_bytes) if zip_bytes else {}
    report = validate_rows(rows, zip_index=zip_index)
    _clear_token(request)
    token = secrets.token_urlsafe(16)
    folder = _staging_root() / token
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "table.bin").write_bytes(table_bytes)
    (folder / "table.name").write_text(table.name or "products.xlsx", encoding="utf-8")
    if zip_bytes:
        (folder / "photos.zip").write_bytes(zip_bytes)
    request.session[IMPORT_SESSION_KEY] = token
    return report


def _confirm(model_admin, request: HttpRequest) -> HttpResponse:
    token = request.session.get(IMPORT_SESSION_KEY)
    if not token:
        messages.error(request, "Сесія перевірки зникла. Завантажте файл ще раз.")
        return redirect(reverse("admin:catalog_product_import"))
    folder = _staging_root() / token
    table_path = folder / "table.bin"
    if not table_path.exists():
        _clear_token(request)
        messages.error(request, "Файл перевірки вже недоступний. Завантажте таблицю ще раз.")
        return redirect(reverse("admin:catalog_product_import"))
    name = (folder / "table.name").read_text(encoding="utf-8") if (folder / "table.name").exists() else "products.xlsx"
    rows = parse_product_file(BytesIO(table_path.read_bytes()), name)
    zip_bytes = (folder / "photos.zip").read_bytes() if (folder / "photos.zip").exists() else b""
    report = persist_report(validate_rows(rows, zip_index=index_zip_photos(zip_bytes) if zip_bytes else {}))
    _clear_token(request)
    if report.created or report.updated:
        messages.success(
            request,
            f"Готово: додано {report.created}, оновлено {report.updated}.",
        )
    if report.errors:
        messages.warning(
            request,
            f"Не записано {report.errors} рядків з помилками. Їх список нижче.",
        )
    context = {
        **model_admin.admin_site.each_context(request),
        "title": "Результат імпорту",
        "opts": model_admin.model._meta,
        "report": report,
        "has_preview": True,
        "confirmed": True,
        "template_url": reverse("admin:catalog_product_import_template"),
        "changelist_url": reverse("admin:catalog_product_changelist"),
    }
    return render(request, "admin/catalog/product/import.html", context)


def import_urls(model_admin):
    return [
        path(
            "import/",
            model_admin.admin_site.admin_view(lambda request: import_view(model_admin, request)),
            name="catalog_product_import",
        ),
        path(
            "import/template/",
            model_admin.admin_site.admin_view(template_download_view),
            name="catalog_product_import_template",
        ),
    ]
