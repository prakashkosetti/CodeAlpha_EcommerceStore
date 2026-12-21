from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Category, Order, Product


class StoreFlowTests(TestCase):
    def setUp(self):
        self.cat = Category.objects.create(name="Electronics", slug="electronics")
        self.p1 = Product.objects.create(category=self.cat, name="Keyboard", slug="keyboard",
                                         description="Clicky", price=Decimal("1000.00"), stock=5)
        self.p2 = Product.objects.create(category=self.cat, name="Mouse", slug="mouse",
                                         description="Quiet", price=Decimal("500.00"), stock=0)
        self.user = User.objects.create_user("asha", "asha@example.com", "pass12345!x")
        self.address = {"full_name": "Asha K", "email": "asha@example.com",
                        "address": "12 MG Road", "city": "Hyderabad", "postal_code": "500001"}

    def test_listing_search_and_detail(self):
        r = self.client.get(reverse("product_list"))
        self.assertContains(r, "Keyboard")
        r = self.client.get(reverse("product_list"), {"q": "mouse"})
        self.assertContains(r, "Mouse")
        self.assertNotContains(r, "Keyboard")
        self.assertContains(self.client.get(self.p1.get_absolute_url()), "Clicky")

    def test_cart_add_update_remove_and_stock_cap(self):
        self.client.post(reverse("cart_add", args=[self.p1.id]), {"quantity": 2})
        self.assertContains(self.client.get(reverse("cart_detail")), "2,000.00")
        self.client.post(reverse("cart_add", args=[self.p1.id]), {"quantity": 99})
        self.assertEqual(self.client.session["cart"][str(self.p1.id)], 5)  # capped at stock
        self.client.post(reverse("cart_add", args=[self.p2.id]), {"quantity": 1})
        self.assertNotIn(str(self.p2.id), self.client.session["cart"])  # out of stock
        self.client.post(reverse("cart_update", args=[self.p1.id]), {"quantity": 1})
        self.assertEqual(self.client.session["cart"][str(self.p1.id)], 1)
        self.client.post(reverse("cart_remove", args=[self.p1.id]))
        self.assertEqual(self.client.session["cart"], {})

    def test_ajax_add_returns_json(self):
        r = self.client.post(reverse("cart_add", args=[self.p1.id]), {"quantity": 1},
                             headers={"x-requested-with": "XMLHttpRequest"})
        self.assertEqual(r.json()["cart_count"], 1)

    def test_checkout_requires_login(self):
        self.client.post(reverse("cart_add", args=[self.p1.id]), {"quantity": 1})
        r = self.client.get(reverse("checkout"))
        self.assertRedirects(r, f"{reverse('login')}?next={reverse('checkout')}")

    def test_place_order_reduces_stock_and_clears_cart(self):
        self.client.login(username="asha", password="pass12345!x")
        self.client.post(reverse("cart_add", args=[self.p1.id]), {"quantity": 2})
        r = self.client.post(reverse("checkout"), self.address)
        order = Order.objects.get()
        self.assertRedirects(r, reverse("order_success", args=[order.pk]))
        self.assertEqual(order.total, Decimal("2000.00"))
        self.p1.refresh_from_db()
        self.assertEqual(self.p1.stock, 3)
        self.assertEqual(self.client.session["cart"], {})
        self.assertContains(self.client.get(reverse("order_history")), f"Order #{order.pk}")

    def test_order_fails_when_stock_ran_out(self):
        self.client.login(username="asha", password="pass12345!x")
        self.client.post(reverse("cart_add", args=[self.p1.id]), {"quantity": 3})
        Product.objects.filter(pk=self.p1.pk).update(stock=1)
        r = self.client.post(reverse("checkout"), self.address)
        self.assertRedirects(r, reverse("cart_detail"))
        self.assertEqual(Order.objects.count(), 0)
        self.p1.refresh_from_db()
        self.assertEqual(self.p1.stock, 1)

    def test_orders_are_private(self):
        order = Order.objects.create(user=self.user, **self.address)
        User.objects.create_user("ravi", "r@example.com", "pass12345!x")
        self.client.login(username="ravi", password="pass12345!x")
        self.assertEqual(self.client.get(reverse("order_success", args=[order.pk])).status_code, 404)

    def test_register_logs_user_in(self):
        r = self.client.post(reverse("register"), {
            "username": "newuser", "email": "n@example.com",
            "password1": "Str0ng-pass-99", "password2": "Str0ng-pass-99"})
        self.assertRedirects(r, reverse("product_list"))
        self.assertTrue(User.objects.filter(username="newuser").exists())
        self.assertIn("_auth_user_id", self.client.session)

    def test_logout_and_login_pages_render(self):
        self.assertContains(self.client.get(reverse("login")), "Log in")
        self.assertContains(self.client.get(reverse("register")), "Create your account")
