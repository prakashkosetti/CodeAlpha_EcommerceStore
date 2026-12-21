from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .cart import Cart
from .forms import CheckoutForm, RegisterForm
from .models import Category, Order, OrderItem, Product


def _is_ajax(request):
    return request.headers.get("x-requested-with") == "XMLHttpRequest"


# ---------- Catalogue ----------
def product_list(request):
    products = Product.objects.filter(is_active=True).select_related("category")
    categories = Category.objects.all()
    query = request.GET.get("q", "").strip()
    category_slug = request.GET.get("category", "")

    if query:
        products = products.filter(Q(name__icontains=query) | Q(description__icontains=query))
    if category_slug:
        products = products.filter(category__slug=category_slug)

    return render(request, "store/product_list.html", {
        "products": products,
        "categories": categories,
        "query": query,
        "active_category": category_slug,
    })


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, is_active=True)
    related = Product.objects.filter(category=product.category, is_active=True).exclude(pk=product.pk)[:4]
    return render(request, "store/product_detail.html", {"product": product, "related": related})


# ---------- Cart ----------
def cart_detail(request):
    return render(request, "store/cart.html", {"cart": Cart(request)})


@require_POST
def cart_add(request, product_id):
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    cart = Cart(request)
    try:
        quantity = max(1, int(request.POST.get("quantity", 1)))
    except ValueError:
        quantity = 1

    if not product.in_stock:
        msg, ok = f"Sorry, {product.name} is out of stock.", False
    else:
        cart.add(product, quantity)
        msg, ok = f"{product.name} added to cart.", True

    if _is_ajax(request):
        return JsonResponse({"ok": ok, "message": msg, "cart_count": len(cart)})
    (messages.success if ok else messages.error)(request, msg)
    return redirect(request.POST.get("next") or "cart_detail")


@require_POST
def cart_update(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    cart = Cart(request)
    try:
        quantity = int(request.POST.get("quantity", 1))
    except ValueError:
        quantity = 1
    cart.add(product, quantity, override=True)

    if _is_ajax(request):
        item_qty = cart.cart.get(str(product.id), 0)
        return JsonResponse({
            "ok": True,
            "quantity": item_qty,
            "subtotal": f"{product.price * item_qty:.2f}",
            "total": f"{cart.total:.2f}",
            "cart_count": len(cart),
        })
    return redirect("cart_detail")


@require_POST
def cart_remove(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    Cart(request).remove(product)
    messages.info(request, f"{product.name} removed from cart.")
    return redirect("cart_detail")


# ---------- Checkout & orders ----------
@login_required
def checkout(request):
    cart = Cart(request)
    if len(cart) == 0:
        messages.info(request, "Your cart is empty.")
        return redirect("product_list")

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    order = form.save(commit=False)
                    order.user = request.user
                    order.save()
                    for item in cart:
                        product = Product.objects.select_for_update().get(pk=item["product"].pk)
                        if product.stock < item["quantity"]:
                            raise ValueError(f"Not enough stock for {product.name}.")
                        OrderItem.objects.create(
                            order=order, product=product,
                            price=product.price, quantity=item["quantity"],
                        )
                        product.stock -= item["quantity"]
                        product.save(update_fields=["stock"])
            except ValueError as exc:
                messages.error(request, str(exc))
                return redirect("cart_detail")
            cart.clear()
            return redirect("order_success", order_id=order.pk)
    else:
        form = CheckoutForm(initial={
            "full_name": request.user.get_full_name(),
            "email": request.user.email,
        })
    return render(request, "store/checkout.html", {"cart": cart, "form": form})


@login_required
def order_success(request, order_id):
    order = get_object_or_404(Order, pk=order_id, user=request.user)
    return render(request, "store/order_success.html", {"order": order})


@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).prefetch_related("items__product")
    return render(request, "store/order_history.html", {"orders": orders})


# ---------- Auth ----------
def register(request):
    if request.user.is_authenticated:
        return redirect("product_list")
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome, {user.username}! Your account has been created.")
            return redirect("product_list")
    else:
        form = RegisterForm()
    return render(request, "registration/register.html", {"form": form})
