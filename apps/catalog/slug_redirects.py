"""301-редиректи зі старих slug (товар / категорія / бренд) на поточні URL."""
from __future__ import annotations

import re

from django.http import HttpResponsePermanentRedirect

SECTION_BY_KIND = {"product": "tovar", "category": "katalog", "brand": "brendy"}
KIND_BY_SECTION = {v: k for k, v in SECTION_BY_KIND.items()}

PATH_RE = re.compile(
    r"^(?P<lang>/(?:ru|en))?/(?P<section>tovar|katalog|brendy)/(?P<slug>[A-Za-z0-9_-]+)/?$"
)


def _model_for(kind: str):
    from .models import Brand, Category, Product

    return {"product": Product, "category": Category, "brand": Brand}[kind]


def current_path(kind: str, slug: str) -> str:
    return f"/{SECTION_BY_KIND[kind]}/{slug}/"


def resolve(kind: str, old_slug: str) -> str | None:
    """Шлях (без мовного префікса) актуальної адреси для старого slug або None."""
    from .models import SlugRedirect

    row = SlugRedirect.objects.filter(kind=kind, old_slug=old_slug).first()
    if row is not None:
        if row.object_id:
            cur = (
                _model_for(kind)
                .objects.filter(pk=row.object_id)
                .values_list("slug", flat=True)
                .first()
            )
            if cur and cur != old_slug:
                return current_path(kind, cur)
            return None
        if row.target_path.startswith("/") and not row.target_path.startswith("//"):
            return row.target_path
    return None


def fallback_pk_suffix(kind: str, old_slug: str) -> str | None:
    """
    Адмінка раніше перейменовувала slug у «<slug>-<pk>» при кожному збереженні.
    Якщо старого slug немає, але є рівно один об'єкт зі slug «<old>-<його pk>» — це він.
    """
    model = _model_for(kind)
    hits = [
        slug
        for pk, slug in model.objects.filter(slug__startswith=f"{old_slug}-").values_list("pk", "slug")[:20]
        if slug == f"{old_slug}-{pk}"
    ]
    if len(hits) == 1:
        return current_path(kind, hits[0])
    return None


def build_redirect(request, lang: str, target_path: str):
    qs = request.META.get("QUERY_STRING", "")
    url = f"{lang or ''}{target_path}"
    if qs:
        url = f"{url}?{qs}"
    return HttpResponsePermanentRedirect(url)
