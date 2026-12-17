from decimal import Decimal

from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from products.models import Product
from .models import CartItem

MAX_QUANTITY = 99


@login_required
@require_POST
@transaction.atomic
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    try:
        quantity = int(request.POST.get("quantity", 1))
    except ValueError:
        return HttpResponseBadRequest("Enter a whole quantity.")
    if not 1 <= quantity <= MAX_QUANTITY:
        return HttpResponseBadRequest("Quantity must be between 1 and 99.")
    item, created = CartItem.objects.select_for_update().get_or_create(
        product=product, user=request.user, defaults={"quantity": quantity}
    )
    if not created:
        item.quantity = min(MAX_QUANTITY, item.quantity + quantity)
        item.save(update_fields=["quantity"])
    return redirect("view_cart")


@login_required
@require_POST
@transaction.atomic
def update_cart_quantity(request, product_id):
    item = get_object_or_404(CartItem.objects.select_for_update(), user=request.user, product_id=product_id)
    action = request.POST.get("action")
    if action not in {"increase", "decrease"}:
        return HttpResponseBadRequest("Choose increase or decrease.")
    item.quantity = min(MAX_QUANTITY, item.quantity + (1 if action == "increase" else -1))
    if item.quantity <= 0:
        item.delete()
    else:
        item.save(update_fields=["quantity"])
    return redirect("view_cart")


@login_required
def view_cart(request):
    items = CartItem.objects.filter(user=request.user).select_related("product")
    total = sum((item.product.price * item.quantity for item in items), Decimal("0.00"))
    return render(request, "cart/cart.html", {"cart_items": items, "total": total})


@login_required
@require_POST
def remove_from_cart(request, product_id):
    CartItem.objects.filter(user=request.user, product_id=product_id).delete()
    return redirect("view_cart")
