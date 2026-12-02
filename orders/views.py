from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from restaurants.models import Dish
from .form import CheckoutForm
from .models import CartItem, Order, OrderItem
from accounts.models import Profile


@login_required
def cart(request):
    items = CartItem.objects.filter(user=request.user).select_related('dish', 'dish__restaurant')
    total = sum(item.subtotal() for item in items)
    return render(request, 'orders/cart.html', {'items': items, 'total': total})


@login_required
@require_POST
def add_to_cart(request, dish_id):
    dish = get_object_or_404(Dish, pk=dish_id, is_available=True)

    # One restaurant per cart
    other_restaurant = CartItem.objects.filter(user=request.user).exclude(dish__restaurant=dish.restaurant).exists()
    if other_restaurant:
        messages.error(request, 'Your cart has items from another restaurant. Clear your cart to order from here.')
        return redirect('cart')

    item, created = CartItem.objects.get_or_create(user=request.user, dish=dish)
    if not created:
        item.quantity += 1
        item.save()
    messages.success(request, f'{dish.name} added to your cart.')
    return redirect('restaurant_detail', pk=dish.restaurant.pk)


@login_required
@require_POST
def update_cart(request, item_id, action):
    item = get_object_or_404(CartItem, pk=item_id, user=request.user)
    if action == 'increase':
        item.quantity += 1
        item.save()
    elif action == 'decrease':
        if item.quantity > 1:
            item.quantity -= 1
            item.save()
        else:
            item.delete()
    elif action == 'remove':
        item.delete()
    return redirect('cart')


@login_required
@require_POST
def clear_cart(request):
    CartItem.objects.filter(user=request.user).delete()
    messages.success(request, 'Your cart has been cleared.')
    return redirect('cart')


@login_required
@login_required
def checkout(request):
    items = CartItem.objects.filter(user=request.user).select_related('dish', 'dish__restaurant')
    if not items:
        return redirect('cart')

    total = sum(item.subtotal() for item in items)
    restaurant = items[0].dish.restaurant
    profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                order = form.save(commit=False)
                order.user = request.user
                order.restaurant = restaurant
                order.total = total
                order.save()
                for item in items:
                    OrderItem.objects.create(
                        order=order,
                        dish=item.dish,
                        dish_name=item.dish.name,
                        price=item.dish.price,
                        quantity=item.quantity,
                    )
                CartItem.objects.filter(user=request.user).delete()

                if request.POST.get('save_address'):
                    profile.address = order.address
                    profile.phone = order.phone
                    profile.save()

            messages.success(request, 'Order placed successfully! 🎉')
            return redirect('order_detail', pk=order.pk)
    else:
        form = CheckoutForm(initial={'address': profile.address, 'phone': profile.phone})

    return render(request, 'orders/checkout.html', {
        'form': form, 'items': items, 'total': total, 'restaurant': restaurant,
    })


@login_required
def order_list(request):
    orders = Order.objects.filter(user=request.user).select_related('restaurant')
    return render(request, 'orders/order_list.html', {'orders': orders})


@login_required
def order_detail(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)
    return render(request, 'orders/order_detail.html', {'order': order})


@login_required
@require_POST
def reorder(request, pk):
    order = get_object_or_404(Order, pk=pk, user=request.user)

    # Start a fresh cart, because a cart can hold only one restaurant
    CartItem.objects.filter(user=request.user).delete()

    added, skipped = 0, 0
    for item in order.items.select_related('dish'):
        dish = item.dish
        if dish and dish.is_available:
            CartItem.objects.create(user=request.user, dish=dish, quantity=item.quantity)
            added += 1
        else:
            skipped += 1

    if added == 0:
        messages.error(request, 'Sorry, none of these dishes are available right now.')
        return redirect('order_detail', pk=order.pk)

    if skipped:
        messages.warning(request, f'{skipped} item(s) are no longer available and were left out.')
    else:
        messages.success(request, 'Items from your previous order were added to the cart.')
    return redirect('cart')