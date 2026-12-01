from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from orders.models import Order
from .forms import ReviewForm
from .models import Restaurant, Category, Review

# Create your views here.

def home(request):
    restaurants = Restaurant.objects.filter(is_open=True)

    q = request.GET.get('q', '').strip()
    cuisine = request.GET.get('cuisine', '')
    category = request.GET.get('category', '')
    veg = request.GET.get('veg', '')
    rating = request.GET.get('rating', '')
    fast = request.GET.get('fast', '')
    sort = request.GET.get('sort', '')

    # Search by restaurant name, cuisine, or dish name
    if q:
        restaurants = restaurants.filter(
            Q(name__icontains=q) | Q(cuisine__icontains=q) | Q(dishes__name__icontains=q)
        ).distinct()

    if cuisine:
        restaurants = restaurants.filter(cuisine=cuisine)
    if category.isdigit():
        restaurants = restaurants.filter(dishes__category_id=category).distinct()
    if veg:
        restaurants = restaurants.filter(is_pure_veg=True)
    if rating:
        restaurants = restaurants.filter(rating__gte=4)
    if fast:
        restaurants = restaurants.filter(delivery_time__lte=30)

    sort_options = {
        'rating': '-rating',
        'time': 'delivery_time',
        'cost_low': 'cost_for_two',
        'cost_high': '-cost_for_two',
    }
    if sort in sort_options:
        restaurants = restaurants.order_by(sort_options[sort])

    cuisines = (Restaurant.objects.filter(is_open=True)
                .values_list('cuisine', flat=True).distinct().order_by('cuisine'))

    return render(request, 'restaurants/home.html', {
        'restaurants': restaurants,
        'categories': Category.objects.all(),
        'cuisines': cuisines,
        'q': q, 'cuisine': cuisine, 'category': category,
        'veg': veg, 'rating': rating, 'fast': fast, 'sort': sort,
        'has_filters': any([q, cuisine, category, veg, rating, fast, sort]),
    })


def restaurant_detail(request, pk):
    restaurant = get_object_or_404(Restaurant, pk=pk)
    dishes = (restaurant.dishes.filter(is_available=True)
              .select_related('category').order_by('category__name', 'name'))
    reviews = restaurant.reviews.select_related('user')

    can_review = False
    my_review = None
    if request.user.is_authenticated:
        can_review = Order.objects.filter(
            user=request.user, restaurant=restaurant, status='delivered'
        ).exists()
        my_review = reviews.filter(user=request.user).first()

    return render(request, 'restaurants/detail.html', {
        'restaurant': restaurant,
        'dishes': dishes,
        'reviews': reviews,
        'can_review': can_review,
        'my_review': my_review,
        'form': ReviewForm(instance=my_review),
    })
    
@login_required
@require_POST
def add_review(request, pk):
    restaurant = get_object_or_404(Restaurant, pk=pk)

    has_ordered = Order.objects.filter(
        user=request.user, restaurant=restaurant, status='delivered'
    ).exists()
    if not has_ordered:
        messages.error(request, 'You can review a restaurant only after your order is delivered.')
        return redirect('restaurant_detail', pk=pk)

    form = ReviewForm(request.POST)
    if form.is_valid():
        Review.objects.update_or_create(
            restaurant=restaurant,
            user=request.user,
            defaults={
                'rating': form.cleaned_data['rating'],
                'comment': form.cleaned_data['comment'],
            },
        )
        messages.success(request, 'Thanks! Your review has been saved.')
    else:
        messages.error(request, 'Please choose a rating between 1 and 5.')
    return redirect('restaurant_detail', pk=pk)