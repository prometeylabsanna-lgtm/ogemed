from django.db import migrations, models

# Старі адреси, що були проіндексовані / відкривались (nginx-логи, admin-логи, дампи).
CATEGORY_OLD = {"kosmetyka": 1, "inektsijni-preparaty": 2}
PRODUCT_OLD = {
    "ochyshchuyucha-pudra-na-osnovi-fermentiv": 139,
    "buster-stop-kuperoz": 140,
    "chervona-maska-z-ekzosomamy-christina-muse-250-ml": 473,
    "pilinh-z-aha-kyslotamy-ta-resveratrolom-christina-line-repair-firm-50-ml": 474,
    "enzymna-pudra-soft-oatmeal-enzyme-powder-wash-50-h": 532,
    "reheneruyuchyy-krem-mus-dlya-chutlyvoyi-shkiry-200-ml-sos-cream-mousse": 551,
    "bp-3-acne-wash-118-ml": 892,
}
# Демо-товар видалено без аналога: ведемо в каталог.
LEGACY_TO_CATALOG = {"bioactive-peptide-serum": "/katalog/"}


def seed(apps, schema_editor):
    SlugRedirect = apps.get_model("catalog", "SlugRedirect")
    Category = apps.get_model("catalog", "Category")
    Product = apps.get_model("catalog", "Product")
    for kind, mapping, model in (("category", CATEGORY_OLD, Category), ("product", PRODUCT_OLD, Product)):
        for old, pk in mapping.items():
            obj = model.objects.filter(pk=pk).first()
            # Лише якщо об'єкт існує і його slug справді інший (на нових БД нічого не створюємо).
            if obj is None or obj.slug == old:
                continue
            SlugRedirect.objects.update_or_create(
                kind=kind, old_slug=old, defaults={"object_id": pk, "note": "backfill 2026-12-15"}
            )
    for old, path in LEGACY_TO_CATALOG.items():
        if not Product.objects.filter(slug=old).exists():
            SlugRedirect.objects.update_or_create(
                kind="product", old_slug=old, defaults={"target_path": path, "note": "backfill: removed demo product"}
            )


class Migration(migrations.Migration):

    dependencies = [
        ("catalog", "0021_add_english_fields"),
    ]

    operations = [
        migrations.CreateModel(
            name="SlugRedirect",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("kind", models.CharField(choices=[("product", "Товар"), ("category", "Категорія"), ("brand", "Бренд")], max_length=16)),
                ("old_slug", models.SlugField(max_length=160)),
                ("object_id", models.PositiveBigIntegerField(blank=True, null=True)),
                ("target_path", models.CharField(blank=True, max_length=255)),
                ("note", models.CharField(blank=True, max_length=200)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={
                "verbose_name": "Редирект slug",
                "verbose_name_plural": "Редиректи slug",
                "constraints": [models.UniqueConstraint(fields=("kind", "old_slug"), name="uniq_slugredirect_kind_old")],
            },
        ),
        migrations.RunPython(seed, migrations.RunPython.noop),
    ]
