from django import forms

from .models import ContactMessage, Subscriber


class ContactForm(forms.ModelForm):
    # Honeypot: real users never see or fill this field.
    website = forms.CharField(required=False, widget=forms.TextInput(attrs={"tabindex": "-1", "autocomplete": "off"}))

    class Meta:
        model = ContactMessage
        fields = ["name", "email", "phone", "organization", "country", "topic", "message"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Your full name", "autocomplete": "name"}),
            "email": forms.EmailInput(attrs={"placeholder": "you@example.com", "autocomplete": "email"}),
            "phone": forms.TextInput(attrs={"placeholder": "+000 000 000", "autocomplete": "tel"}),
            "organization": forms.TextInput(attrs={"placeholder": "Company (optional)", "autocomplete": "organization"}),
            "country": forms.TextInput(attrs={"placeholder": "Country", "autocomplete": "country-name"}),
            "message": forms.Textarea(attrs={"rows": 5, "placeholder": "How can we help?"}),
        }
        labels = {"organization": "Organization", "topic": "What is this about?"}

    def clean_website(self):
        if self.cleaned_data.get("website"):
            raise forms.ValidationError("Spam detected.")
        return ""


class SubscribeForm(forms.ModelForm):
    class Meta:
        model = Subscriber
        fields = ["email"]
        widgets = {"email": forms.EmailInput(attrs={"placeholder": "Your email address", "autocomplete": "email"})}

    def validate_unique(self):
        # Re-subscribing an existing address is handled in the view, not an error.
        pass
