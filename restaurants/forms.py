from django import forms
from .models import Review


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'comment']
        widgets = {
            'rating': forms.Select(
                choices=[(5, '★★★★★  Excellent'), (4, '★★★★  Good'), (3, '★★★  Average'),
                         (2, '★★  Poor'), (1, '★  Terrible')],
                attrs={'class': 'form-select'},
            ),
            'comment': forms.Textarea(
                attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Tell others about the food and delivery (optional)'}
            ),
        }