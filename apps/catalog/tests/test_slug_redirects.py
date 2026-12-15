from django.test import TestCase

from apps.catalog.models import Brand, Category, Product, SlugRedirect


class SlugRedirectTests(TestCase):
    def setUp(self):
        self.brand = Brand.objects.create(slug="b1", name_uk="B1")
        self.cat = Category.objects.create(slug="cat-old", name_uk="Кат")
        self.p = Product.objects.create(slug="prod-old", name_uk="Тов", brand=self.brand, primary_category=self.cat, sku="X1")

    def test_slug_change_records_redirect_single_hop(self):
        self.p.slug = "prod-new"
        self.p.save()
        self.p.slug = "prod-newer"
        self.p.save()
        for old in ("prod-old", "prod-new"):
            r = self.client.get(f"/tovar/{old}/?a=1&b=2")
            self.assertEqual(r.status_code, 301)
            self.assertEqual(r["Location"], "/tovar/prod-newer/?a=1&b=2")
        r = self.client.get("/ru/tovar/prod-old")
        self.assertEqual((r.status_code, r["Location"]), (301, "/ru/tovar/prod-newer/"))
        r = self.client.get("/en/tovar/prod-old/")
        self.assertEqual((r.status_code, r["Location"]), (301, "/en/tovar/prod-newer/"))

    def test_category_redirect_and_no_loop(self):
        self.cat.slug = "cat-new"
        self.cat.save()
        r = self.client.get("/katalog/cat-old/")
        self.assertEqual((r.status_code, r["Location"]), (301, "/katalog/cat-new/"))
        # повернули старий slug — редирект на нього зникає, ніяких петель
        self.cat.slug = "cat-old"
        self.cat.save()
        self.assertFalse(SlugRedirect.objects.filter(kind="category", old_slug="cat-old").exists())
        self.assertEqual(self.client.get("/katalog/cat-old/").status_code, 200)

    def test_pk_suffix_fallback(self):
        Product.objects.filter(pk=self.p.pk).update(slug=f"prod-old-{self.p.pk}")
        r = self.client.get("/tovar/prod-old/")
        self.assertEqual((r.status_code, r["Location"]), (301, f"/tovar/prod-old-{self.p.pk}/"))

    def test_unknown_stays_404(self):
        self.assertEqual(self.client.get("/tovar/nope-nope/").status_code, 404)


class AdminSlugLockTests(TestCase):
    def test_saving_existing_category_keeps_slug(self):
        from django.contrib import admin
        from django.contrib.auth import get_user_model
        from django.contrib.admin.utils import flatten_fieldsets

        cat = Category.objects.create(slug="keep-me", name_uk="Інша назва")
        user = get_user_model().objects.create(username="t_admin", is_staff=True, is_superuser=True)
        self.client.force_login(user)
        ma = admin.site._registry[Category]
        from django.test import RequestFactory

        rf = RequestFactory().get("/x")
        rf.user = user
        fs = ma.get_fieldsets(rf, cat)
        Form = ma.get_form(rf, cat, fields=flatten_fieldsets(fs))
        data = {"slug": "keep-me", "name_uk": "Інша назва", "is_active": "on", "sort_order": "0", "parent": ""}
        form = Form(data=data, instance=cat)
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data["slug"], "keep-me")
        saved = form.save()
        self.assertEqual(saved.slug, "keep-me")
