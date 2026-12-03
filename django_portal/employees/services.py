import httpx
from django.conf import settings


class OrderServiceError(Exception):
    pass


def get_orders() -> list[dict]:
    try:
        response = httpx.get(
            f"{settings.FASTAPI_ORDER_SERVICE_URL}/orders",
            timeout=5.0,
        )
        response.raise_for_status()
        orders = response.json()
    except httpx.HTTPError as exc:
        raise OrderServiceError("Order Service request failed") from exc
    except ValueError as exc:
        raise OrderServiceError("Order Service returned invalid JSON") from exc

    required_fields = {"id", "customer", "total", "status"}
    if not isinstance(orders, list) or any(
        not isinstance(order, dict) or not required_fields.issubset(order)
        for order in orders
    ):
        raise OrderServiceError("Order Service returned an invalid response")

    return orders
