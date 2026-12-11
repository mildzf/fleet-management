from django import forms
from .models import DriverProfile, DriverLicence, DriverAuthorisation


class DriverRegistrationForm(forms.ModelForm):
    class Meta:
        model = DriverProfile
        fields = ("user", "authorised_since", "notes")


class DriverLicenceForm(forms.ModelForm):
    class Meta:
        model = DriverLicence
        fields = ("driver", "licence_number", "issuing_authority", "issuing_country", "issued_on", "expires_on")


class DriverAuthorisationForm(forms.ModelForm):
    class Meta:
        model = DriverAuthorisation
        fields = ("driver", "vehicle_category", "licence", "valid_from", "valid_until", "restrictions")

    def clean(self):
        data = super().clean()
        if not data.get("licence"):
            self.add_error("licence", "Verified licence required.")
        return data


class ReasonForm(forms.Form):
    reason = forms.CharField(max_length=2000, widget=forms.Textarea)
