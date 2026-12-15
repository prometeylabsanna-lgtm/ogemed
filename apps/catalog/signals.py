from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from .models import Brand, Category, Product, ProductVariant, SlugRedirect


@receiver(post_save, sender=ProductVariant)
def refresh_product_search_text(sender, instance: ProductVariant, **kwargs):
    product = instance.product
    product.rebuild_search_text()
    Product.objects.filter(pk=product.pk).update(search_text=product.search_text)


# --- Історія slug: старий URL → 301 на актуальний ---------------------------------

_KIND_BY_MODEL = {Product: "product", Category: "category", Brand: "brand"}


def _remember_old_slug(sender, instance, **kwargs):
    if kwargs.get("raw") or instance.pk is None or instance._state.adding:
        return
    old = sender.objects.filter(pk=instance.pk).values_list("slug", flat=True).first()
    instance._slug_before_save = old


def _record_slug_change(sender, instance, created=False, **kwargs):
    if kwargs.get("raw"):
        return
    kind = _KIND_BY_MODEL[sender]
    # Новий slug не може лишатись «старим» для іншого редиректу.
    SlugRedirect.objects.filter(kind=kind, old_slug=instance.slug).delete()
    old = getattr(instance, "_slug_before_save", None)
    if created or not old or old == instance.slug:
        return
    SlugRedirect.objects.update_or_create(
        kind=kind,
        old_slug=old,
        defaults={"object_id": instance.pk, "target_path": "", "note": "auto: slug changed"},
    )
    # Раніше записані старі slug цього об'єкта вказують на об'єкт (не на slug) — ланцюжків немає.
    instance._slug_before_save = None


for _model in (Product, Category, Brand):
    pre_save.connect(_remember_old_slug, sender=_model, dispatch_uid=f"slug_before_{_model.__name__}")
    post_save.connect(_record_slug_change, sender=_model, dispatch_uid=f"slug_after_{_model.__name__}")
