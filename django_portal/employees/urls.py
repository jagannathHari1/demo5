from django.urls import path

from . import views


urlpatterns = [
    path("", views.employee_list, name="employee-list"),
    path("orders/", views.order_list, name="order-list"),
]
