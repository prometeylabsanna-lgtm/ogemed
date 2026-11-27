from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils.translation import get_language, gettext_lazy as _

from apps.core.fields import OptimizedImageField
from apps.core.html_text import plain_text
from apps.core.mixins import pick_localized
from apps.core.image_processing import MAX_SIDE_HERO

from .about_content import AboutContent  # noqa: F401
from .info_page_models import InfoPageMeta, InfoPageSection  # noqa: F401


class CMSPage(models.Model):

    slug = models.SlugField(_("Slug"), max_length=120, unique=True)
    page_key = models.CharField(
        _("Ключ сторінки"),
        max_length=64,
        blank=True,
        help_text=_("about, shipping, returns, contacts, privacy, offer"),
    )
    title_uk = models.CharField(_("Заголовок (UK)"), max_length=255)
    title_ru = models.CharField(_("Заголовок (RU)"), max_length=255, blank=True)
    title_en = models.CharField(_("Заголовок (EN)"), max_length=255, blank=True)
    body_uk = models.TextField(_("Текст (UK)"), blank=True)
    body_ru = models.TextField(_("Текст (RU)"), blank=True)
    body_en = models.TextField(_("Текст (EN)"), blank=True)
    is_published = models.BooleanField(_("Опубліковано"), default=True)
    sort_order = models.PositiveIntegerField(_("Порядок"), default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("CMS-сторінка")
        verbose_name_plural = _("CMS-сторінки")
        ordering = ["sort_order", "title_uk"]

    def __str__(self) -> str:
        return self.title_uk

    @property
    def title(self) -> str:
        return plain_text(pick_localized(self, "title"))

    @property
    def body(self) -> str:
        return pick_localized(self, "body")

    def get_absolute_url(self) -> str:
        key_to_name = {
            "about": "cms:about",
            "contacts": "cms:contacts",
            "shipping": "cms:shipping",
            "returns": "cms:returns",
            "privacy": "cms:privacy",
            "offer": "cms:offer",
        }
        name = key_to_name.get(self.page_key)
        if name:
            return reverse(name)
        slug_to_name = {
            "pro-nas": "cms:about",
            "kontakty": "cms:contacts",
            "dostavka-i-oplata": "cms:shipping",
            "povernennya": "cms:returns",
            "polityka-konfidentsiynosti": "cms:privacy",
            "publichna-oferta": "cms:offer",
        }
        return reverse(slug_to_name.get(self.slug, "cms:about"))


class HeroSlide(models.Model):
    title_uk = models.CharField(_("Заголовок (UK)"), max_length=255)
    title_ru = models.CharField(_("Заголовок (RU)"), max_length=255, blank=True)
    title_en = models.CharField(_("Заголовок (EN)"), max_length=255, blank=True)
    subtitle_uk = models.CharField(_("Підзаголовок (UK)"), max_length=255, blank=True)
    subtitle_ru = models.CharField(_("Підзаголовок (RU)"), max_length=255, blank=True)
    subtitle_en = models.CharField(_("Підзаголовок (EN)"), max_length=255, blank=True)
    cta_label_uk = models.CharField(
        _("Текст кнопки (UK)"), max_length=80, blank=True, default="Дивитись"
    )
    cta_label_ru = models.CharField(
        _("Текст кнопки (RU)"), max_length=80, blank=True, default="Смотреть"
    )
    cta_label_en = models.CharField(
        _("Текст кнопки (EN)"), max_length=80, blank=True, default="View"
    )
    cta_url = models.CharField(
        _("Посилання кнопки"), max_length=255, blank=True, default="/katalog/"
    )
    image = OptimizedImageField(
        _("Зображення"),
        upload_to="hero/",
        blank=True,
        max_side=MAX_SIDE_HERO,
        help_text=_(
            "Банер: Desktop ≈1920×800; на мобільному обрізання по центру. "
            "Формат: JPG, PNG або WebP. Вага до 20 МБ (краще до 3 МБ)."
        ),
    )
    is_active = models.BooleanField(_("Активний"), default=True)
    sort_order = models.PositiveIntegerField(_("Порядок"), default=0)

    class Meta:
        verbose_name = _("Hero-слайд")
        verbose_name_plural = _("Hero-слайди")
        ordering = ["sort_order", "id"]

    def __str__(self) -> str:
        return self.title_uk

    def _loc(self, base: str) -> str:
        return plain_text(pick_localized(self, base))

    @property
    def title(self) -> str:
        return self._loc("title")

    @property
    def subtitle(self) -> str:
        return self._loc("subtitle")

    @property
    def cta_label(self) -> str:
        return self._loc("cta_label")


class Lead(models.Model):
    class LeadType(models.TextChoices):
        CALLBACK = "callback", _("Передзвоніть мені")
        FEEDBACK = "feedback", _("Зворотний звʼязок")
        STOCK_NOTIFY = "stock_notify", _("Повідомити про надходження")

    lead_type = models.CharField(
        _("Тип"),
        max_length=32,
        choices=LeadType.choices,
        default=LeadType.CALLBACK,
    )
    name = models.CharField(_("Імʼя"), max_length=120)
    phone = models.CharField(_("Телефон"), max_length=32)
    email = models.EmailField(_("Email"), blank=True)
    message = models.TextField(_("Повідомлення"), blank=True)
    honeypot = models.CharField(
        _("Антиспам"), max_length=120, blank=True, editable=False
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="leads",
        verbose_name=_("Користувач"),
    )
    is_processed = models.BooleanField(_("Оброблено"), default=False)
    created_at = models.DateTimeField(_("Створено"), auto_now_add=True)

    class Meta:
        verbose_name = _("Лід")
        verbose_name_plural = _("Ліди")
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.name} ({self.phone})"


# Proxy-моделі для сайдбару «Юридичні сторінки» (єдиний редактор).
class LegalAboutPage(CMSPage):
    class Meta:
        proxy = True
        verbose_name = _("Про нас")
        verbose_name_plural = _("Про нас")


class LegalContactsPage(CMSPage):
    class Meta:
        proxy = True
        verbose_name = _("Контакти")
        verbose_name_plural = _("Контакти")


class LegalShippingPage(CMSPage):
    class Meta:
        proxy = True
        verbose_name = _("Доставка і оплата")
        verbose_name_plural = _("Доставка і оплата")


class LegalReturnsPage(CMSPage):
    class Meta:
        proxy = True
        verbose_name = _("Повернення")
        verbose_name_plural = _("Повернення")


class LegalPrivacyPage(CMSPage):
    class Meta:
        proxy = True
        verbose_name = _("Конфіденційність")
        verbose_name_plural = _("Конфіденційність")


class LegalOfferPage(CMSPage):
    class Meta:
        proxy = True
        verbose_name = _("Оферта")
        verbose_name_plural = _("Оферта")
