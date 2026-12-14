from django.contrib import messages
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.core.exceptions import PermissionDenied
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import (
    TemplateView,
    ListView,
    DetailView,
    CreateView,
    UpdateView,
)
from django.http import Http404
from django.db import IntegrityError
from django.db.models import Count, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import BookingFilterForm, BookingForm
from .models import Booking, Consultation, User
from .services import RuleError, cancel_booking, save_booking_form


class AccountLoginView(LoginView):
    def post(self, request, *args, **kwargs):
        from .api import throttle

        try:
            throttle(request, "login")
        except RuleError as exc:
            form = self.get_form()
            form.is_valid()
            form.add_error(None, str(exc))
            response = self.form_invalid(form)
            response.status_code = 429
            return response
        return super().post(request, *args, **kwargs)


class DataMixin:
    title = "Консультант"

    def get_context_data(self, **kwargs):
        return super().get_context_data(title=self.title, **kwargs)


@method_decorator(ensure_csrf_cookie, name="dispatch")
class HomeView(DataMixin, TemplateView):
    template_name = "index.html"
    title = "Консультант — учебные встречи"


class BookingListView(LoginRequiredMixin, DataMixin, ListView):
    template_name = "schedule/booking_list.html"
    paginate_by = 10
    title = "Мои записи"

    def get_queryset(self):
        request = self.request
        form = BookingFilterForm(request.GET)
        bookings = Booking.objects.for_user(request.user).with_details()
        if form.is_valid():
            data = form.cleaned_data
            if data["date_from"]:
                bookings = bookings.filter(
                    consultation__starts_at__date__gte=data["date_from"]
                )
            if data["date_to"]:
                bookings = bookings.filter(
                    consultation__starts_at__date__lte=data["date_to"]
                )
            if data["teacher"]:
                bookings = bookings.filter(consultation__teacher=data["teacher"])
            if data["status"]:
                bookings = bookings.filter(status=data["status"])
            if data["q"]:
                bookings = bookings.filter(
                    Q(consultation__topic__icontains=data["q"])
                    | Q(consultation__teacher__first_name__icontains=data["q"])
                    | Q(consultation__teacher__last_name__icontains=data["q"])
                    | Q(consultation__teacher__username__icontains=data["q"])
                )
            ordering = {
                "date": ("consultation__starts_at", "pk"),
                "-date": ("-consultation__starts_at", "-pk"),
                "teacher": (
                    "consultation__teacher__last_name",
                    "consultation__starts_at",
                    "pk",
                ),
            }
            bookings = bookings.order_by(*ordering.get(data["sort"], ordering["date"]))
        else:
            bookings = bookings.none()
        self.filter_form = form
        return bookings

    def get_context_data(self, **kwargs):
        return super().get_context_data(form=self.filter_form, **kwargs)


class BookingDetailView(LoginRequiredMixin, DataMixin, DetailView):
    pk_url_kwarg = "booking_id"
    template_name = "booking_detail.html"
    title = "Карточка записи"

    def get_queryset(self):
        return Booking.objects.for_user(self.request.user).with_details()


class BookingEditor(LoginRequiredMixin, DataMixin):
    form_class = BookingForm
    template_name = "schedule/booking_form.html"
    http_method_names = ["get", "post", "head", "options"]

    def get_form_kwargs(self):
        if self.request.user.role != User.Role.STUDENT:
            raise PermissionDenied
        return dict(super().get_form_kwargs(), student=self.request.user)

    def form_valid(self, form):
        try:
            self.object = save_booking_form(form, self.request.user)
        except RuleError as exc:
            form.add_error(None, str(exc))
        except IntegrityError:
            form.add_error(None, "Время уже занято. Выберите другую консультацию.")
        else:
            messages.success(self.request, "Запись сохранена.")
            return redirect(self.object)
        return self.form_invalid(form)


class BookingCreateView(BookingEditor, CreateView):
    title = "Новая запись"


class BookingUpdateView(BookingEditor, UpdateView):
    title = "Изменить запись"
    pk_url_kwarg = "booking_id"

    def get_queryset(self):
        return Booking.objects.filter(student=self.request.user).with_details()

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        if (
            obj.status != Booking.Status.ACTIVE
            or obj.consultation.starts_at <= timezone.now()
        ):
            raise Http404
        return obj


@login_required
@require_POST
def booking_cancel(request, booking_id):
    booking = get_object_or_404(Booking.objects.for_user(request.user), pk=booking_id)
    try:
        cancel_booking(request.user, booking.pk)
    except RuleError as exc:
        if exc.status == 403:
            raise PermissionDenied(str(exc)) from exc
        messages.error(request, str(exc))
    else:
        messages.success(request, "Запись отменена. Время снова свободно.")
    return redirect(booking)


def consultation_detail(request, slug):
    slot = get_object_or_404(Consultation.objects.select_related("teacher"), slug=slug)
    available = slot.starts_at > timezone.now() and not slot.bookings.active().exists()
    return render(
        request,
        "schedule/consultation_detail.html",
        {"slot": slot, "available": available},
    )


@login_required
def statistics(request):
    bookings = Booking.objects.for_user(request.user)
    totals = bookings.aggregate(
        total=Count("pk"),
        active=Count("pk", filter=Q(status=Booking.Status.ACTIVE)),
        cancelled=Count("pk", filter=Q(status=Booking.Status.CANCELLED)),
        completed=Count("pk", filter=Q(status=Booking.Status.COMPLETED)),
        minutes=Sum("duration_minutes", default=0),
    )
    by_teacher = (
        bookings.order_by()
        .values(
            "consultation__teacher__username",
            "consultation__teacher__first_name",
            "consultation__teacher__last_name",
        )
        .annotate(total=Count("pk"))
        .order_by("-total", "consultation__teacher__username")
    )
    return render(
        request,
        "schedule/statistics.html",
        {"totals": totals, "by_teacher": by_teacher},
    )
