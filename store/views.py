from django.shortcuts import render, redirect, get_object_or_404
from .models import Product, Order, OrderItem, Customer
from django.contrib.auth.models import User
from django.contrib.auth import login
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required


# HOME PAGE
def home(request):
    products = Product.objects.all()
    return render(request, 'home.html', {'products': products})


# =========================
# SIGNUP WITH ADDRESS & PHONE
# =========================
def signup(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        phone = request.POST.get('phone')
        address = request.POST.get('address')

        user = User.objects.create_user(username=username, password=password)
        Customer.objects.create(user=user, phone=phone, address=address)

        login(request, user)
        return redirect('home')

    return render(request, 'signup.html')


# =========================
# ADD TO CART
# =========================
def add_to_cart(request, product_id):
    cart = request.session.get('cart', {})

    if str(product_id) in cart:
        cart[str(product_id)] += 1
    else:
        cart[str(product_id)] = 1

    request.session['cart'] = cart
    return redirect('home')


# =========================
# REMOVE FROM CART
# =========================
def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})

    if str(product_id) in cart:
        del cart[str(product_id)]

    request.session['cart'] = cart
    return redirect('cart')


# =========================
# CART VIEW
# =========================
def cart_view(request):
    cart = request.session.get('cart', {})
    products = []
    total = 0

    for product_id, quantity in cart.items():
        product = get_object_or_404(Product, id=product_id)
        product.quantity = quantity
        products.append(product)
        total += product.price * quantity

    return render(request, 'cart.html', {
        'products': products,
        'total': total
    })


# =========================
# CHECKOUT (COD)
# =========================
@login_required
def checkout(request):
    cart = request.session.get('cart', {})
    total = 0

    order = Order.objects.create(user=request.user)

    for product_id, quantity in cart.items():
        product = Product.objects.get(id=product_id)
        total += product.price * quantity

        OrderItem.objects.create(
            order=order,
            product=product,
            quantity=quantity,
            price=product.price
        )

    order.total_amount = total
    order.save()

    request.session['cart'] = {}

    return render(request, 'order_success.html', {'order': order})


# =========================
# MY ORDERS PAGE
# =========================
@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'my_orders.html', {'orders': orders})
