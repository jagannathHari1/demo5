import logging

from django.shortcuts import render

from .models import Employee
from .services import OrderServiceError, get_orders


logger = logging.getLogger(__name__)


def employee_list(request):
    employees = Employee.objects.all()
    return render(
        request,
        "employees/employee_list.html",
        {"employees": employees},
    )


def order_list(request):
    try:
        orders = get_orders()
    except OrderServiceError:
        logger.exception("Could not retrieve orders from the Order Service")
        return render(
            request,
            "employees/order_list.html",
            {"service_unavailable": True},
            status=503,
        )

    return render(
        request,
        "employees/order_list.html",
        {"orders": orders, "service_unavailable": False},
    )
