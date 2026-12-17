from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.views.decorators.http import require_POST
from decimal import Decimal
from cart.models import CartItem
from .models import Order, OrderItem
from django.http import HttpResponseBadRequest


@login_required
def checkout_review(request):

    cart_items = CartItem.objects.select_related("product").filter(user=request.user)

    if not cart_items.exists():
        return redirect("view_cart")

    total = Decimal("0.00")

    enriched_items = []

    for item in cart_items:
        subtotal = item.product.price * item.quantity
        total += subtotal

        enriched_items.append({
            "product": item.product,
            "quantity": item.quantity,
            "price": item.product.price,
            "subtotal": subtotal
        })

    return render(request, "orders/checkout_review.html", {
        "cart_items": enriched_items,
        "total": total
    })


@login_required
@require_POST
@transaction.atomic
def confirm_order(request):
    lines = list(CartItem.objects.select_for_update().select_related("product").filter(
        user=request.user
    ).order_by("pk"))
    if not lines:
        return redirect("view_cart")
    total = sum(line.product.price * line.quantity for line in lines)
    order = Order.objects.create(user=request.user, total_amount=total)
    OrderItem.objects.bulk_create([
        OrderItem(order=order, product=line.product, quantity=line.quantity, price=line.product.price)
        for line in lines
    ])
    CartItem.objects.filter(pk__in=[line.pk for line in lines]).delete()
    return redirect("payment_page", order_id=order.pk)


@login_required
def order_success(request, order_id):

    order = get_object_or_404(Order, id=order_id, user=request.user)

    if order.status == "PENDING":
        return redirect("payment_page", order_id=order.id)

    if order.status == "CANCELLED":
        return redirect("order_failed", order_id=order.id)

    return render(request, "orders/order_success.html", {
        "order": order
    })

@login_required
def order_history(request):

    orders = request.user.orders.all().order_by("-created_at")

    return render(request, "orders/order_history.html", {
        "orders": orders
    })


@login_required
def payment_page(request, order_id):

    order = get_object_or_404(Order, id=order_id, user=request.user)

    if order.status != "PENDING":
        return redirect("order_success", order_id=order.id)

    return render(request, "orders/payment_page.html", {
        "order": order
    })


@login_required
@require_POST
@transaction.atomic
def process_payment(request, order_id):
    order = get_object_or_404(Order.objects.select_for_update(), pk=order_id, user=request.user)
    if order.status == "PENDING":
        result = request.POST.get("payment_result")
        if result not in {"success", "fail"}:
            return HttpResponseBadRequest("Choose a demo payment outcome.")
        order.status = "COMPLETED" if result == "success" else "CANCELLED"
        order.save(update_fields=["status"])
    destination = "order_success" if order.status == "COMPLETED" else "order_failed"
    return redirect(destination, order_id=order.pk)


@login_required
def order_failed(request, order_id):

    order = get_object_or_404(Order, id=order_id, user=request.user)

    if order.status != "CANCELLED":
        return redirect("order_success", order_id=order_id)
    return render(request, "orders/order_failed.html", {
        "order": order
    })