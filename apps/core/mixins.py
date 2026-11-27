"""Shared abstract mixins."""
from apps.core.html_text import is_rich_field_base, plain_text
from django.db import models
from django.utils.translation import get_language, gettext_lazy as _

def pick_localized(obj, field_base: str, language: str | None = None) -> str:
    """Content in the active language, falling back to Ukrainian when empty."""
    lang = (language or get_language() or "uk")[:2]
    if lang not in {"uk", "ru", "en"}:
        lang = "uk"
    value = getattr(obj, f"{field_base}_{lang}", "") or ""
    if not value and lang != "uk":
        value = getattr(obj, f"{field_base}_uk", "") or ""
    return value




class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(_("Створено"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Оновлено"), auto_now=True)

    class Meta:
        abstract = True


class SeoFieldsMixin(models.Model):
    seo_title_uk = models.CharField(_("SEO title (UK)"), max_length=255, blank=True)
    seo_title_ru = models.CharField(_("SEO title (RU)"), max_length=255, blank=True)
    seo_title_en = models.CharField(_("SEO title (EN)"), max_length=255, blank=True)
    seo_description_uk = models.TextField(_("SEO description (UK)"), blank=True)
    seo_description_ru = models.TextField(_("SEO description (RU)"), blank=True)
    seo_description_en = models.TextField(_("SEO description (EN)"), blank=True)

    class Meta:
        abstract = True

    def _seo_localized(self, field_base: str) -> str:
        return plain_text(pick_localized(self, field_base), single_line=True)

    @property
    def seo_title(self) -> str:
        return self._seo_localized("seo_title")

    @property
    def seo_description(self) -> str:
        return self._seo_localized("seo_description")


class LocalizedCharMixin(models.Model):
    """Requires concrete name_uk / name_ru / name_en fields on subclass."""

    class Meta:
        abstract = True

    def localized(self, field_base: str) -> str:
        value = pick_localized(self, field_base)
        if is_rich_field_base(field_base):
            return value
        return plain_text(value)
