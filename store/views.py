from django.shortcuts import render, redirect, get_object_or_404
from .models import Product, Order, OrderItem
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required


# HOME PAGE
def home(request):
    products = Product.objects.all()
    return render(request, 'home.html', {'products': products})


# SIGNUP
def signup(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('login')
    else:
        form = UserCreationForm()

    return render(request, 'signup.html', {'form': form})


# ADD TO CART
def add_to_cart(request, product_id):
    cart = request.session.get('cart', {})

    if str(product_id) in cart:
        cart[str(product_id)] += 1
    else:
        cart[str(product_id)] = 1

    request.session['cart'] = cart
    return redirect('home')


# REMOVE FROM CART
def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})

    if str(product_id) in cart:
        del cart[str(product_id)]

    request.session['cart'] = cart
    return redirect('cart')


# CART VIEW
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


# CHECKOUT
# CHECKOUT
@login_required
def checkout(request):
    cart = request.session.get('cart', {})

    if not cart:
        return redirect('cart')

    if request.method == "POST":
        phone = request.POST.get("phone")
        address = request.POST.get("address")

        total = 0

        order = Order.objects.create(
            user=request.user,
            total_amount=0,
            phone=phone,
            address=address
        )

        for product_id, quantity in cart.items():
            product = Product.objects.get(id=product_id)

            # Check stock
            if product.stock < quantity:
                return redirect('cart')

            total += product.price * quantity

            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                price=product.price
            )

            # Decrease stock
            product.stock -= quantity
            product.save()

        order.total_amount = total
        order.save()

        request.session['cart'] = {}

        return render(request, 'order_success.html', {'order': order})

    return render(request, 'checkout.html')


# MY ORDERS VIEW
@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'my_orders.html', {'orders': orders})
