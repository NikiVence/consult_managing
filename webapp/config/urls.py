from django.contrib import admin
from django.urls import path
from schedule import api, accounts
from django.contrib.auth import views as auth
from django.views.generic import TemplateView
from schedule import views
from django.conf import settings
from django.urls import include

account = "registration/account.html"
urlpatterns = [
    path("accounts/signup/", accounts.SignupView.as_view(), name="signup"),
    path(
        "accounts/signup/done/",
        TemplateView.as_view(
            template_name=account, extra_context={"title": "Регистрация завершена"}
        ),
        name="signup_done",
    ),
    path("accounts/profile/", accounts.ProfileView.as_view(), name="profile"),
    path("accounts/logout/", auth.LogoutView.as_view(next_page="login"), name="logout"),
    path(
        "accounts/password_change/",
        auth.PasswordChangeView.as_view(template_name=account),
        name="password_change",
    ),
    path(
        "accounts/password_change/done/",
        auth.PasswordChangeDoneView.as_view(template_name=account),
        name="password_change_done",
    ),
    path(
        "accounts/password_reset/",
        auth.PasswordResetView.as_view(
            template_name=account, email_template_name="registration/reset.txt"
        ),
        name="password_reset",
    ),
    path(
        "accounts/password_reset/done/",
        auth.PasswordResetDoneView.as_view(template_name=account),
        name="password_reset_done",
    ),
    path(
        "accounts/reset/<uidb64>/<token>/",
        auth.PasswordResetConfirmView.as_view(template_name=account),
        name="password_reset_confirm",
    ),
    path(
        "accounts/reset/done/",
        auth.PasswordResetCompleteView.as_view(template_name=account),
        name="password_reset_complete",
    ),
    path("accounts/login/", views.AccountLoginView.as_view(), name="login"),
    path("bookings/", views.BookingListView.as_view(), name="booking_list"),
    path("bookings/new/", views.BookingCreateView.as_view(), name="booking_create"),
    path(
        "bookings/<int:booking_id>/edit/",
        views.BookingUpdateView.as_view(),
        name="booking_edit",
    ),
    path(
        "bookings/<int:booking_id>/cancel/", views.booking_cancel, name="booking_cancel"
    ),
    path(
        "consultations/<slug:slug>/",
        views.consultation_detail,
        name="consultation_detail",
    ),
    path("statistics/", views.statistics, name="statistics"),
    path("", views.HomeView.as_view(), name="home"),
    path("admin/", admin.site.urls),
    path(
        "bookings/<int:booking_id>/",
        views.BookingDetailView.as_view(),
        name="booking_detail",
    ),
    path("api/docs/", api.docs),
    path("api/openapi.json", api.openapi),
    path("api/csrf/", api.csrf_token),
    path("api/auth/register/", api.register),
    path("api/auth/login/", api.sign_in),
    path("api/auth/logout/", api.sign_out),
    path("api/auth/me/", api.me),
    path("api/consultations/", api.consultations),
    path("api/bookings/", api.bookings),
    path("api/bookings/<int:booking_id>/cancel/", api.cancel),
    path("health/live/", api.live),
    path("health/ready/", api.ready),
]
if settings.DEBUG_TOOLBAR:
    urlpatterns += [path("__debug__/", include("debug_toolbar.urls"))]
