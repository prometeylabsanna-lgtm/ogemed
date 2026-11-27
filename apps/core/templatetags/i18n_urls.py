"""Template filters: prefix in-site links with the active language."""

from django import template
from django.utils.safestring import mark_safe

from apps.core.i18n_urls import localize_internal_url, localize_urls_in_html

register = template.Library()


@register.filter(name="localize_url")
def localize_url_filter(url: str) -> str:
    """Prefix a single internal path (/katalog/) with /en/ or /ru/ when needed."""
    return localize_internal_url(url)


@register.filter(name="localize_urls")
def localize_urls_filter(html: str) -> str:
    """Rewrite in-site href/action/hx-* inside an HTML fragment from the CMS."""
    return mark_safe(localize_urls_in_html(html))
