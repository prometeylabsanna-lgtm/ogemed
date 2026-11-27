"""Відновити повний текст юридичних сторінок: intro + секції → один body."""

from django.db import migrations

def _plain_to_html(text: str) -> str:
    text = (text or "").strip()
    if not text:
        return ""
    if "<" in text and ">" in text:
        return text
    return "<p>" + text.replace("\n", "<br>") + "</p>"


def _merge_sections_html(apps, page_key: str, lang: str, include_inactive: bool = False) -> str:
    """Історична модель: лише поля uk/ru, без live-сервісу."""
    InfoPageSection = apps.get_model("cms", "InfoPageSection")
    qs = InfoPageSection.objects.filter(page_key=page_key).order_by("sort_order", "id")
    if not include_inactive:
        qs = qs.filter(is_active=True)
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


def _wrap_intro(intro: str) -> str:
    intro = (intro or "").strip()
    if not intro:
        return ""
    if "<" in intro and ">" in intro:
        return intro
    return f"<p>{intro}</p>"


def _combine(intro: str, merged: str) -> str:
    merged = (merged or "").strip()
    intro_html = _wrap_intro(intro)
    if not merged:
        return intro_html
    if not intro_html:
        return merged
    # Уже злито раніше — не дублюємо
    probe = intro_html.replace("<p>", "").replace("</p>", "").strip()[:40]
    if probe and probe in merged:
        return merged
    if "<h2>" in (intro or "") and intro_html.strip() == merged.strip():
        return merged
    # Якщо в body уже є заголовки секцій — лишаємо як є
    if "<h2>" in (intro or "") and merged[:50] in intro:
        return intro_html
    return f"{intro_html.rstrip()}\n{merged}"


def forwards(apps, schema_editor):
    CMSPage = apps.get_model("cms", "CMSPage")
    InfoPageSection = apps.get_model("cms", "InfoPageSection")

    for key in PAGE_KEYS:
        page = CMSPage.objects.filter(page_key=key).first()
        if page is None:
            continue

        # Усі секції (і активні, і вимкнені після 0016)
        merged_uk = _merge_sections_html(apps, key, "uk", include_inactive=True)
        merged_ru = _merge_sections_html(apps, key, "ru", include_inactive=True)
        if not merged_uk and not merged_ru:
            continue

        new_uk = _combine(page.body_uk or "", merged_uk)
        new_ru = _combine(page.body_ru or "", merged_ru)

        update_fields = []
        if new_uk != (page.body_uk or ""):
            page.body_uk = new_uk
            update_fields.append("body_uk")
        if new_ru != (page.body_ru or ""):
            page.body_ru = new_ru
            update_fields.append("body_ru")
        if update_fields:
            page.save(update_fields=update_fields)

        InfoPageSection.objects.filter(page_key=key).update(is_active=False)


def backwards(apps, schema_editor):
    # Не розбираємо HTML назад у секції
    pass


class Migration(migrations.Migration):
    dependencies = [
        ("cms", "0016_merge_info_sections_into_body"),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]
