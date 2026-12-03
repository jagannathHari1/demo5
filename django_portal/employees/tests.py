from unittest.mock import Mock, patch

from django.test import TestCase
from django.urls import reverse

from .models import Employee
from .services import OrderServiceError, get_orders


class EmployeePortalTests(TestCase):
    def test_employee_list_displays_employee_records(self):
        Employee.objects.create(
            name="Rahul Sharma",
            email="rahul@example.com",
            department="IT",
            salary="50000.00",
        )

        response = self.client.get(reverse("employee-list"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Rahul Sharma")
        self.assertContains(response, "rahul@example.com")

    @patch("employees.views.get_orders", return_value=[
        {"id": 101, "customer": "Rahul", "total": 2500, "status": "PLACED"}
    ])
    def test_order_page_displays_service_orders(self, _get_orders):
        response = self.client.get(reverse("order-list"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Rahul")
        self.assertContains(response, "PLACED")

    @patch("employees.views.get_orders", side_effect=OrderServiceError)
    def test_order_page_shows_error_when_service_is_unavailable(self, _get_orders):
        response = self.client.get(reverse("order-list"))

        self.assertEqual(response.status_code, 503)
        self.assertContains(response, "temporarily unavailable", status_code=503)


class OrderServiceClientTests(TestCase):
    @patch("employees.services.httpx.get")
    def test_get_orders_uses_configured_service_and_validates_response(self, get):
        get.return_value = Mock(
            json=Mock(return_value=[
                {"id": 101, "customer": "Rahul", "total": 2500, "status": "PLACED"}
            ])
        )

        orders = get_orders()

        self.assertEqual(orders[0]["id"], 101)
        self.assertEqual(get.call_args.args[0], "http://127.0.0.1:8001/orders")
        self.assertEqual(get.call_args.kwargs["timeout"], 5.0)

    @patch("employees.services.httpx.get")
    def test_get_orders_rejects_invalid_response_shape(self, get):
        get.return_value = Mock(json=Mock(return_value={"unexpected": "object"}))

        with self.assertRaises(OrderServiceError):
            get_orders()
