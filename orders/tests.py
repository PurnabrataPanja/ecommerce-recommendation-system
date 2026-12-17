from decimal import Decimal

from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse

from cart.models import CartItem
from products.models import Product
from .models import Order


class DemoCheckoutTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.buyer = User.objects.create_user(username="buyer")
        cls.other = User.objects.create_user(username="other")
        cls.product = Product.objects.create(name="Daypack", price=Decimal("19.95"))

    def setUp(self):
        self.client.force_login(self.buyer)

    def test_cart_writes_require_post_and_csrf(self):
        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.force_login(self.buyer)
        for route in ("add_to_cart", "remove_from_cart", "update_cart_quantity"):
            url = reverse(route, args=[self.product.pk])
            self.assertEqual(self.client.get(url).status_code, 405)
            self.assertEqual(csrf_client.post(url).status_code, 403)
        self.assertFalse(CartItem.objects.exists())

    def test_checkout_records_total_once_and_payment_is_final(self):
        self.client.post(reverse("add_to_cart", args=[self.product.pk]), {"quantity": 2})
        self.client.post(reverse("confirm_order"))
        self.client.post(reverse("confirm_order"))
        order = Order.objects.get()
        self.assertEqual(order.total_amount, Decimal("39.90"))
        self.assertEqual(order.items.get().price, self.product.price)
        self.assertFalse(CartItem.objects.exists())
        url = reverse("process_payment", args=[order.pk])
        self.assertEqual(self.client.post(url, {"payment_result": "typo"}).status_code, 400)
        for result in ("success", "fail"):
            self.client.post(url, {"payment_result": result})
        order.refresh_from_db()
        self.assertEqual(order.status, "COMPLETED")
        self.assertContains(self.client.get(reverse("order_history")), f"Order #{order.pk}")

    def test_order_pages_and_payment_are_scoped_to_the_owner(self):
        order = Order.objects.create(user=self.other)
        for route in ("payment_page", "order_success", "order_failed"):
            self.assertEqual(self.client.get(reverse(route, args=[order.pk])).status_code, 404)
        url = reverse("process_payment", args=[order.pk])
        self.assertEqual(self.client.post(url, {"payment_result": "success"}).status_code, 404)
        order.refresh_from_db()
        self.assertEqual(order.status, "PENDING")
        self.assertNotContains(self.client.get(reverse("order_history")), f"Order #{order.pk}")
