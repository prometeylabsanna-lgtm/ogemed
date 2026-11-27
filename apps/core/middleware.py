"""Middleware: адмінка UA, CSP, media cache."""
from __future__ import annotations

from django.conf import settings
from django.utils import translation


class ForceAdminUkrainianMiddleware:
    """Адмінка завжди українською, незалежно від cookie / Accept-Language."""

    def __init__(self, get_response):
        self.get_response = get_response
        self._prefix = f"/{(getattr(settings, 'ADMIN_URL', 'admin') or 'admin').strip('/')}/"

    def __call__(self, request):
        if not request.path.startswith(self._prefix):
            return self.get_response(request)

        # override тримає uk на весь request (activate інколи скидає LocaleMiddleware / view).
        with translation.override("uk"):
            request.LANGUAGE_CODE = "uk"
            response = self.get_response(request)
        response.headers.setdefault("Content-Language", "uk")
        return response


class ContentSecurityPolicyMiddleware:
    """Enforce a baseline CSP without Trusted Types (HTMX-safe)."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if "Content-Security-Policy" in response:
            return response
        admin_prefix = f"/{(getattr(settings, 'ADMIN_URL', 'admin') or 'admin').strip('/')}/"
        if request.path.startswith(admin_prefix):
            return response
        img_src = "'self' data: blob:"
        s3_domain = (getattr(settings, "AWS_S3_CUSTOM_DOMAIN", "") or "").strip()
        if s3_domain:
            img_src = f"{img_src} https://{s3_domain}"
        endpoint = (getattr(settings, "AWS_S3_ENDPOINT_URL", "") or "").strip()
        if endpoint.startswith("http"):
            img_src = f"{img_src} {endpoint}"
        csp = (
            "default-src 'self'; "
            "base-uri 'self'; "
            "object-src 'none'; "
            "frame-ancestors 'none'; "
            "frame-src 'self' https://www.google.com https://maps.google.com "
            "https://www.openstreetmap.org; "
            "form-action 'self' https://pay.monobank.ua https://www.monobank.ua "
            "https://*.monobank.ua https://pay.mbnk.biz https://*.mbnk.biz; "
            f"img-src {img_src}; "
            "font-src 'self'; "
            "style-src 'self' 'unsafe-inline'; "
            "script-src 'self'; "
            "connect-src 'self'; "
            "upgrade-insecure-requests"
        )
        response["Content-Security-Policy"] = csp
        return response


class MediaCacheControlMiddleware:
    """Довгий Cache-Control для /media/ коли Django сам віддає файли."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        path = request.path or ""
        if path.startswith("/media/") and response.status_code == 200:
            if "Cache-Control" not in response:
                response["Cache-Control"] = "public, max-age=86400"
        return response


class LocalizeInternalLinksMiddleware:
    """Rewrite unprefixed in-site href/action/hx-* so /en/ and /ru/ stay in-language.

    Does not change CMS/DB values. Skips admin, non-HTML, and language-switcher
    ``next`` fields (those are ``value=``, not href/action).
    """

    def __init__(self, get_response):
        self.get_response = get_response
        self._admin_prefix = f"/{(getattr(settings, 'ADMIN_URL', 'admin') or 'admin').strip('/')}/"

    def __call__(self, request):
        response = self.get_response(request)
        if request.path.startswith(self._admin_prefix):
            return response
        if getattr(response, "streaming", False):
            return response
        if response.status_code == 204:
            return response
        ctype = (response.get("Content-Type") or "").lower()
        if "text/html" not in ctype and "application/xhtml+xml" not in ctype:
            return response
        content = response.content
        if not content:
            return response
        try:
            text = content.decode(response.charset or "utf-8")
        except (LookupError, UnicodeDecodeError):
            return response
        from django.utils.translation import get_language
        from apps.core.i18n_urls import localize_urls_in_html

        language = (get_language() or getattr(request, "LANGUAGE_CODE", None) or "uk")[:2]
        updated = localize_urls_in_html(text, language)
        if updated != text:
            response.content = updated.encode(response.charset or "utf-8")
            if "Content-Length" in response:
                response["Content-Length"] = str(len(response.content))
        return response

