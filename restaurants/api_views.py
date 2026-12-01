from rest_framework import generics
from .models import Restaurant
from .serializers import RestaurantListSerializer, RestaurantDetailSerializer


class RestaurantListAPI(generics.ListAPIView):
    serializer_class = RestaurantListSerializer

    def get_queryset(self):
        qs = Restaurant.objects.filter(is_open=True).order_by('id')
        params = self.request.query_params
        if params.get('cuisine'):
            qs = qs.filter(cuisine=params['cuisine'])
        if params.get('veg'):
            qs = qs.filter(is_pure_veg=True)
        if params.get('q'):
            qs = qs.filter(name__icontains=params['q'])
        return qs


class RestaurantDetailAPI(generics.RetrieveAPIView):
    queryset = Restaurant.objects.filter(is_open=True)
    serializer_class = RestaurantDetailSerializer