from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST
from restaurants.models import Dish
from .forms import DishForm

from orders.models import Order

# Create your views here.

NEXT_STATUS = {
    'placed': 'preparing',
    'preparing': 'out_for_delivery',
    'out_for_delivery': 'delivered',
}


def owner_required(view_func):
    """Allow only logged-in users who own at least one restaurant."""
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not request.user.restaurants.exists():
            messages.error(request, 'You do not have a restaurant account.')
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return wrapper


@owner_required
def dashboard(request):
    all_orders = Order.objects.filter(restaurant__owner=request.user)

    status = request.GET.get('status', '')
    orders = all_orders.select_related('restaurant', 'user').prefetch_related('items')
    if status:
        orders = orders.filter(status=status)

    start_of_today = timezone.localtime().replace(hour=0, minute=0, second=0, microsecond=0)
    today_orders = all_orders.filter(created_at__gte=start_of_today)

    stats = {
        'new': all_orders.filter(status='placed').count(),
        'active': all_orders.filter(status__in=['preparing', 'out_for_delivery']).count(),
        'today': today_orders.count(),
        'revenue': today_orders.filter(status='delivered').aggregate(t=Sum('total'))['t'] or 0,
    }

    return render(request, 'dashboard/dashboard.html', {
        'orders': orders,
        'stats': stats,
        'status': status,
        'status_choices': Order.STATUS_CHOICES,
    })


@owner_required
@require_POST
def update_status(request, order_id):
    # restaurant__owner=request.user stops owners touching other restaurants' orders
    order = get_object_or_404(Order, pk=order_id, restaurant__owner=request.user)
    action = request.POST.get('action')

    if action == 'next' and order.status in NEXT_STATUS:
        order.status = NEXT_STATUS[order.status]
        order.save()
        messages.success(request, f'Order #{order.pk} is now "{order.get_status_display()}".')
    elif action == 'cancel' and order.status in ('placed', 'preparing'):
        order.status = 'cancelled'
        order.save()
        messages.success(request, f'Order #{order.pk} was cancelled.')

    return redirect('dashboard')


@owner_required
def menu(request):
    dishes = (Dish.objects.filter(restaurant__owner=request.user)
              .select_related('restaurant', 'category')
              .order_by('restaurant__name', 'category__name', 'name'))
    return render(request, 'dashboard/menu.html', {'dishes': dishes})


@owner_required
def dish_add(request):
    form = DishForm(request.POST or None, request.FILES or None, owner=request.user)
    if request.method == 'POST' and form.is_valid():
        dish = form.save()
        messages.success(request, f'"{dish.name}" added to the menu.')
        return redirect('dashboard_menu')
    return render(request, 'dashboard/dish_form.html', {'form': form, 'title': 'Add a dish'})


@owner_required
def dish_edit(request, pk):
    dish = get_object_or_404(Dish, pk=pk, restaurant__owner=request.user)
    form = DishForm(request.POST or None, request.FILES or None, instance=dish, owner=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, f'"{dish.name}" updated.')
        return redirect('dashboard_menu')
    return render(request, 'dashboard/dish_form.html', {'form': form, 'title': f'Edit {dish.name}'})


@owner_required
@require_POST
def dish_toggle(request, pk):
    dish = get_object_or_404(Dish, pk=pk, restaurant__owner=request.user)
    dish.is_available = not dish.is_available
    dish.save(update_fields=['is_available'])
    state = 'visible to customers' if dish.is_available else 'hidden from customers'
    messages.success(request, f'"{dish.name}" is now {state}.')
    return redirect('dashboard_menu')


@owner_required
@require_POST
def dish_delete(request, pk):
    dish = get_object_or_404(Dish, pk=pk, restaurant__owner=request.user)
    name = dish.name
    dish.delete()
    messages.success(request, f'"{name}" was deleted.')
    return redirect('dashboard_menu')