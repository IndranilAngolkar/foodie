from django import forms
from restaurants.models import Dish, Restaurant


class DishForm(forms.ModelForm):
    class Meta:
        model = Dish
        fields = ['restaurant', 'category', 'name', 'description',
                  'price', 'image', 'is_veg', 'is_available']
        widgets = {'description': forms.Textarea(attrs={'rows': 3})}

    def __init__(self, *args, owner=None, **kwargs):
        super().__init__(*args, **kwargs)
        # Owners can only pick their own restaurants
        if owner:
            self.fields['restaurant'].queryset = Restaurant.objects.filter(owner=owner)
        # Bootstrap styling for every field
        for field in self.fields.values():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs['class'] = 'form-check-input'
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs['class'] = 'form-select'
            else:
                field.widget.attrs['class'] = 'form-control'