"""Злити InfoPageSection у CMSPage.body — один редактор на сторінку."""

from django.db import migrations

def _plain_to_html(text: str) -> str:
    text = (text or "").strip()
    if not text:
        return ""
    if "<" in text and ">" in text:
        return text
    return "<p>" + text.replace("\n", "<br>") + "</p>"


def _merge_sections_html(apps, page_key: str, lang: str) -> str:
    """Історична модель: лише поля uk/ru, без live-сервісу."""
    InfoPageSection = apps.get_model("cms", "InfoPageSection")
    qs = InfoPageSection.objects.filter(page_key=page_key, is_active=True).order_by(
        "sort_order", "id"
    )
    chunks = []
    for row in qs.only(
        "layout",
        "heading_uk",
        "heading_ru",
        "subheading_uk",
        "subheading_ru",
        "body_uk",
        "body_ru",
    ):
        heading = getattr(row, f"heading_{lang}", "") or row.heading_uk or ""
        subheading = getattr(row, f"subheading_{lang}", "") or ""
        body = getattr(row, f"body_{lang}", "") or ""
        if lang != "uk" and not (body or "").strip():
            body = row.body_uk
        if lang != "uk" and not (subheading or "").strip():
            subheading = row.subheading_uk
        parts = []
        if (heading or "").strip():
            parts.append(f"<h2>{heading.strip()}</h2>")
        if (row.layout or "") != "prose" and (subheading or "").strip():
            parts.append(f"<p><strong>{subheading.strip()}</strong></p>")
        body_html = _plain_to_html(body)
        if body_html:
            parts.append(body_html)
        html = "\n".join(parts)
        if html.strip():
            chunks.append(html)
    return "\n".join(chunks)



PAGE_KEYS = ("shipping", "returns", "privacy", "offer")

SLUG_BY_KEY = {
    "shipping": "dostavka-i-oplata",
    "returns": "povernennya",
    "privacy": "polityka-konfidentsiynosti",
    "offer": "publichna-oferta",
}

TITLE_BY_KEY = {
    "shipping": ("Доставка і оплата", "Доставка и оплата"),
    "returns": ("Повернення", "Возврат"),
    "privacy": ("Політика конфіденційності", "Политика конфиденциальности"),
    "offer": ("Публічна оферта", "Публичная оферта"),
}


def _is_blank_html(value: str) -> bool:
    text = (value or "").strip()
    if not text:
        return True
    stripped = (
        text.replace("&nbsp;", " ")
        .replace("<p>", "")
        .replace("</p>", "")
        .replace("<br>", "")
        .replace("<br/>", "")
        .replace("<br />", "")
        .strip()
    )
    return not stripped


def forwards(apps, schema_editor):
    CMSPage = apps.get_model("cms", "CMSPage")
    InfoPageSection = apps.get_model("cms", "InfoPageSection")

    for key in PAGE_KEYS:
        page = CMSPage.objects.filter(page_key=key).first()
        if page is None:
            page = CMSPage.objects.filter(slug=SLUG_BY_KEY[key]).first()
        if page is None:
            title_uk, title_ru = TITLE_BY_KEY[key]
            page = CMSPage.objects.create(
                slug=SLUG_BY_KEY[key],
                page_key=key,
                title_uk=title_uk,
                title_ru=title_ru,
                body_uk="",
                body_ru="",
                is_published=True,
            )
        elif not page.page_key:
            page.page_key = key
            page.save(update_fields=["page_key"])

        merged_uk = _merge_sections_html(apps, key, "uk")
        merged_ru = _merge_sections_html(apps, key, "ru")

        update_fields: list[str] = []
        # Не чіпаємо body, якщо адмін уже заповнив текст — лише доливаємо, коли порожньо.
        # (Повне відновлення intro+секції — у 0017.)
        if merged_uk and _is_blank_html(page.body_uk):
            page.body_uk = merged_uk
            update_fields.append("body_uk")
        if merged_ru and _is_blank_html(page.body_ru):
            page.body_ru = merged_ru
            update_fields.append("body_ru")

        if update_fields:
            page.save(update_fields=update_fields)

        # Не вимикаємо секції тут — 0017 зливає й вимикає після відновлення.


def backwards(apps, schema_editor):
    InfoPageSection = apps.get_model("cms", "InfoPageSection")
    InfoPageSection.objects.filter(page_key__in=PAGE_KEYS).update(is_active=True)


class Migration(migrations.Migration):
    dependencies = [
        ("cms", "0015_legal_page_proxies"),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]
