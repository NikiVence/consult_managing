from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView

from .models import User
from .views import DataMixin


class EmailMixin:
    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if (
            User.objects.filter(email__iexact=email)
            .exclude(pk=self.instance.pk)
            .exists()
        ):
            raise forms.ValidationError("Этот адрес уже используется.")
        return email


class SignupForm(EmailMixin, UserCreationForm):
    email = forms.EmailField(label="Электронная почта")

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "first_name", "last_name", "email")


class ProfileForm(EmailMixin, forms.ModelForm):
    email = forms.EmailField(label="Электронная почта")

    class Meta:
        model = User
        fields = ("first_name", "last_name", "email")


class SignupView(DataMixin, CreateView):
    title = "Регистрация"
    form_class = SignupForm
    template_name = "registration/account.html"
    success_url = reverse_lazy("signup_done")


class ProfileView(LoginRequiredMixin, SuccessMessageMixin, DataMixin, UpdateView):
    title = "Мой профиль"
    form_class = ProfileForm
    template_name = "registration/account.html"
    success_url = reverse_lazy("profile")
    success_message = "Профиль обновлён."

    def get_object(self, queryset=None):
        return self.request.user
