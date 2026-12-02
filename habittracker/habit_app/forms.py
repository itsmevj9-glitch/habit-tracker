from django import forms
from .models import HabitTarget


class HabitTargetForm(forms.ModelForm):
    class Meta:
        model = HabitTarget
        fields = ["current_value", "target_value"]
        widgets = {
            "current_value": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "step": "0.01",
                    "placeholder": "Enter current value",
                }
            ),
            "target_value": forms.NumberInput(
                attrs={
                    "class": "form-control",
                    "step": "0.01",
                    "placeholder": "Enter target value",
                }
            ),
        }
