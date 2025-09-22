from django import forms
from django.contrib.auth.hashers import check_password
from .models import SCUsername

class UserCreateForm(forms.Form):
    descr = forms.CharField(label="Full Name / Username", max_length=40)
    dept  = forms.CharField(label="Department", max_length=100)
    password = forms.CharField(widget=forms.PasswordInput)
    confirm  = forms.CharField(widget=forms.PasswordInput, label="Confirm Password")

    def clean_descr(self):
        descr = self.cleaned_data['descr']
        # check case-insensitive duplicate
        if SCUsername.objects.filter(descr__iexact=descr).exists():
            raise forms.ValidationError("This username is already taken. Please choose another.")
        return descr

    def clean(self):
        cleaned = super().clean()
        if cleaned.get('password') != cleaned.get('confirm'):
            raise forms.ValidationError("Passwords do not match.")
        return cleaned


class LoginForm(forms.Form):
    username = forms.CharField(label="Username")
    password = forms.CharField(widget=forms.PasswordInput)

    def authenticate(self):
        uname = self.cleaned_data['username']
        pwd = self.cleaned_data['password']

        try:
            user = SCUsername.objects.get(descr__iexact=uname)
        except SCUsername.DoesNotExist:
            return None

        if user.check_password(pwd):
            return user
        return None
    