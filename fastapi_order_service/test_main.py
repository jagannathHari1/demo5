import unittest

from fastapi.testclient import TestClient

from fastapi_order_service import main


class OrderApiTests(unittest.TestCase):
    def setUp(self):
        self.original_orders = main.orders
        main.orders = [
            main.Order(id=101, customer="Rahul", total=2500, status="PLACED")
        ]
        self.client = TestClient(main.app)

    def tearDown(self):
        main.orders = self.original_orders

    def test_list_orders(self):
        response = self.client.get("/orders")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()[0]["id"], 101)

    def test_get_missing_order_returns_not_found(self):
        response = self.client.get("/orders/999")

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "Order not found")

    def test_create_order_and_reject_duplicate_id(self):
        order = {
            "id": 102,
            "customer": "Priya",
            "total": 4500,
            "status": "PLACED",
        }

        created = self.client.post("/orders", json=order)
        duplicate = self.client.post("/orders", json=order)

        self.assertEqual(created.status_code, 201)
        self.assertEqual(duplicate.status_code, 409)

    def test_create_order_validates_request(self):
        response = self.client.post(
            "/orders",
            json={"id": -1, "customer": "", "total": -5, "status": "PLACED"},
        )

        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
