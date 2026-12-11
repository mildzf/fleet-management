from django import forms
from .models import Vehicle, VehicleDocument
from django.core.exceptions import ValidationError


def validate_pdf(file):
    if file.size > 5 * 1024 * 1024 or not file.name.lower().endswith(".pdf"):
        raise ValidationError("Upload a PDF no larger than 5 MB.")
    header = file.read(5)
    file.seek(0)
    if header != b"%PDF-":
        raise ValidationError("Invalid PDF header.")


class VehicleRegistrationForm(forms.ModelForm):
    class Meta:
        model = Vehicle
        fields = ("fleet_number", "registration_number", "vin", "make", "model", "manufacture_year", "colour", "category", "branch", "department", "fuel_type", "fuel_tank_capacity", "current_odometer", "assignment_mode", "acquisition_date", "acquisition_cost")


class VehicleDetailsForm(forms.ModelForm):
    class Meta:
        model = Vehicle
        fields = ("registration_number", "vin", "make", "model", "manufacture_year", "colour", "fuel_tank_capacity", "assignment_mode", "acquisition_date", "acquisition_cost")


class VehicleDocumentForm(forms.ModelForm):
    document = forms.FileField(validators=[validate_pdf])

    class Meta:
        model = VehicleDocument
        fields = ("vehicle", "document_type", "reference_number", "issued_on", "expires_on", "document")

    def clean(self):
        data = super().clean()
        if data.get("issued_on") and data.get("expires_on") and data["expires_on"] < data["issued_on"]:
            self.add_error("expires_on", "Expiry precedes issue date.")
        return data
