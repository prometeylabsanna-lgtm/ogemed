"""Fill empty (or stale) *_en fields from the English copy catalog.

Reusable on production later:

    python manage.py fill_english_translations
    python manage.py fill_english_translations --dry-run
    python manage.py fill_english_translations --overwrite

Does not change uk/ru content. By default only fills empty English fields,
and also replaces English that was clearly copied from Ukrainian or Russian
(Cyrillic identical to uk/ru) or the stub hero CTA "View".
"""

from __future__ import annotations

import re

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.core.data.english_translations import (
    ABOUT_DEFAULTS,
    ATTRIBUTE_VALUES,
    ATTRIBUTES,
    BRAND_TAGLINES,
    CATEGORIES,
    CMS_PAGES,
    HERO_SLIDES,
    PRODUCTS,
    SITE_BLOCK_COPY_AS_IS,
    SITE_BLOCKS,
    SITE_SETTINGS,
    is_latin_or_code,
    lookup_uk,
    volume_to_en,
)


def _has_cyrillic(text: str) -> bool:
    return re.search(r"[А-Яа-яЁёІіЇїЄєҐґ]", text or "") is not None


def _should_write(current: str, new: str, overwrite: bool) -> bool:
    if not (new or "").strip():
        return False
    current = (current or "").strip()
    if not current:
        return True
    if overwrite:
        return current != new.strip()
    if current == "View" and new.strip() != "View":
        return True
    if current == new.strip():
        return False
    if _has_cyrillic(current):
        return True
    return False


class Command(BaseCommand):
    help = (
        "Заповнює англійські поля (*_en) з каталогу apps/core/data/"
        "english_translations.py. Без --overwrite не затирає вже добрий англійський текст."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Показати, що зміниться, без запису в базу.",
        )
        parser.add_argument(
            "--overwrite",
            action="store_true",
            help="Замінити вже заповнені *_en значеннями з каталогу.",
        )

    def handle(self, *args, **options):
        self.dry = options["dry_run"]
        self.overwrite = options["overwrite"]
        self.stats: dict[str, int] = {}

        if self.dry:
            self._run()
        else:
            with transaction.atomic():
                self._run()

        self.stdout.write("—")
        for key, count in sorted(self.stats.items()):
            self.stdout.write(f"{key}: {count}")
        if self.dry:
            self.stdout.write(self.style.WARNING("dry-run: база не змінена"))
        else:
            self.stdout.write(self.style.SUCCESS("Готово."))

    def _bump(self, key: str, n: int = 1) -> None:
        self.stats[key] = self.stats.get(key, 0) + n

    def _set(self, obj, field: str, value: str, label: str) -> bool:
        current = getattr(obj, field) or ""
        if not _should_write(current, value, self.overwrite):
            return False
        if not self.dry:
            setattr(obj, field, value)
        self._bump(label)
        return True

    def _run(self) -> None:
        self._categories()
        self._brands()
        self._attributes()
        self._products()
        self._site_blocks()
        self._site_settings()
        self._hero()
        self._cms_pages()
        self._about()
        from django.core.cache import cache
        if not self.dry:
            cache.clear()

    def _categories(self) -> None:
        from apps.catalog.models import Category

        for obj in Category.objects.all():
            en = CATEGORIES.get(obj.slug) or lookup_uk(obj.name_uk) or (
                obj.name_uk if is_latin_or_code(obj.name_uk) else ""
            )
            changed = self._set(obj, "name_en", en, "category.name_en")
            if obj.description_uk:
                desc = lookup_uk(obj.description_uk) or ""
                if desc:
                    changed = self._set(obj, "description_en", desc, "category.description_en") or changed
            if changed and not self.dry:
                obj.save()

    def _brands(self) -> None:
        from apps.catalog.models import Brand

        for obj in Brand.objects.all():
            changed = False
            name_en = obj.name_uk if is_latin_or_code(obj.name_uk) else (lookup_uk(obj.name_uk) or "")
            changed = self._set(obj, "name_en", name_en, "brand.name_en") or changed
            tag = BRAND_TAGLINES.get(obj.slug) or lookup_uk(obj.tagline_uk) or ""
            if tag:
                changed = self._set(obj, "tagline_en", tag, "brand.tagline_en") or changed
            if obj.description_uk:
                desc = lookup_uk(obj.description_uk) or ""
                if desc:
                    changed = self._set(obj, "description_en", desc, "brand.description_en") or changed
            if changed and not self.dry:
                obj.save()

    def _attributes(self) -> None:
        from apps.catalog.models import Attribute, AttributeValue

        for obj in Attribute.objects.all():
            en = ATTRIBUTES.get(obj.slug) or lookup_uk(obj.name_uk) or ""
            if self._set(obj, "name_en", en, "attribute.name_en") and not self.dry:
                obj.save()

        for obj in AttributeValue.objects.select_related("attribute"):
            slug = obj.attribute.slug if obj.attribute_id else ""
            en = (
                ATTRIBUTE_VALUES.get((slug, obj.name_uk))
                or volume_to_en(obj.name_uk)
                or lookup_uk(obj.name_uk)
                or (obj.name_uk if is_latin_or_code(obj.name_uk) else "")
            )
            if self._set(obj, "name_en", en, "attribute_value.name_en") and not self.dry:
                obj.save()

    def _products(self) -> None:
        from apps.catalog.models import Product, ProductImage

        for obj in Product.objects.all():
            data = PRODUCTS.get(obj.sku) or {}
            changed = False
            name = data.get("name") or lookup_uk(obj.name_uk) or (
                obj.name_uk if is_latin_or_code(obj.name_uk) else ""
            )
            changed = self._set(obj, "name_en", name, "product.name_en") or changed
            for field, key in (
                ("short_description_en", "short_description"),
                ("description_en", "description"),
                ("seo_title_en", "seo_title"),
                ("seo_description_en", "seo_description"),
            ):
                value = data.get(key) or lookup_uk(getattr(obj, field.replace("_en", "_uk")) or "") or ""
                if value:
                    changed = self._set(obj, field, value, f"product.{field}") or changed
            if changed and not self.dry:
                obj.save()

        for obj in ProductImage.objects.select_related("product"):
            en = (
                (PRODUCTS.get(obj.product.sku) or {}).get("name")
                or lookup_uk(obj.alt_uk)
                or (obj.alt_uk if is_latin_or_code(obj.alt_uk) else "")
            )
            if self._set(obj, "alt_en", en, "product_image.alt_en") and not self.dry:
                obj.save()

    def _site_blocks(self) -> None:
        from apps.core.models import SiteBlock

        for obj in SiteBlock.objects.all():
            uk = obj.text_html_uk or ""
            if obj.key in SITE_BLOCK_COPY_AS_IS:
                en = uk
            else:
                en = SITE_BLOCKS.get(obj.key) or lookup_uk(uk) or ""
                if not en and is_latin_or_code(uk):
                    en = uk
            if self._set(obj, "text_html_en", en, "siteblock.text_html_en") and not self.dry:
                obj.save()

    def _site_settings(self) -> None:
        from apps.core.models import SiteSettings

        obj = SiteSettings.objects.first()
        if not obj:
            return
        changed = False
        for field, key in (("brand_tagline_en", "brand_tagline"),):
            value = SITE_SETTINGS.get(key) or lookup_uk(getattr(obj, field.replace("_en", "_uk")) or "") or ""
            changed = self._set(obj, field, value, f"sitesettings.{field}") or changed
        if obj.address_uk and not (obj.address_en or "").strip():
            # leave empty if no translation; addresses often stay as-is
            if is_latin_or_code(obj.address_uk):
                changed = self._set(obj, "address_en", obj.address_uk, "sitesettings.address_en") or changed
        if obj.work_hours_uk:
            en = lookup_uk(obj.work_hours_uk) or (obj.work_hours_uk if is_latin_or_code(obj.work_hours_uk) else "")
            if en:
                changed = self._set(obj, "work_hours_en", en, "sitesettings.work_hours_en") or changed
        if changed and not self.dry:
            obj.save()

    def _hero(self) -> None:
        from apps.cms.models import HeroSlide

        for obj in HeroSlide.objects.all():
            data = HERO_SLIDES.get(obj.title_uk) or {}
            changed = False
            for field, key in (("title_en", "title"), ("subtitle_en", "subtitle"), ("cta_label_en", "cta_label")):
                value = data.get(key) or lookup_uk(getattr(obj, field.replace("_en", "_uk")) or "") or ""
                if value:
                    changed = self._set(obj, field, value, f"heroslide.{field}") or changed
            if changed and not self.dry:
                obj.save()

    def _cms_pages(self) -> None:
        from apps.cms.models import CMSPage

        existing = {p.slug: p for p in CMSPage.objects.all()}
        for slug, data in CMS_PAGES.items():
            obj = existing.get(slug)
            if obj is None:
                if data.get("title_uk"):
                    self._bump("cms_page.created")
                    if not self.dry:
                        obj = CMSPage.objects.create(
                            slug=slug,
                            page_key=data.get("page_key") or slug,
                            title_uk=data["title_uk"],
                            title_ru=data.get("title_ru") or "",
                            title_en=data["title"],
                            body_uk=data.get("body_uk") or "",
                            body_ru=data.get("body_ru") or "",
                            body_en=data.get("body") or "",
                            is_published=True,
                            sort_order=data.get("sort_order") or 0,
                        )
                    continue
                continue
            changed = self._set(obj, "title_en", data["title"], "cms_page.title_en")
            # Fill body_en only when uk body already exists, so EN does not
            # grow a short body while UK still uses structured legal sections.
            if (obj.body_uk or "").strip() and data.get("body"):
                changed = self._set(obj, "body_en", data["body"], "cms_page.body_en") or changed
            if changed and not self.dry:
                obj.save()

    def _about(self) -> None:
        from apps.cms.about_content import AboutContent

        obj = AboutContent.objects.first()
        if obj is None:
            self._bump("about_content.created")
            if not self.dry:
                obj = AboutContent.load()
            else:
                return
        changed = False
        for base, en in ABOUT_DEFAULTS.items():
            field = f"{base}_en"
            if hasattr(obj, field):
                changed = self._set(obj, field, en, f"about.{field}") or changed
        if changed and not self.dry:
            obj.save()
