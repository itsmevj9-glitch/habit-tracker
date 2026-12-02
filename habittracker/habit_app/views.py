from django.contrib.auth.models import User
from django.contrib.auth.decorators import user_passes_test
from django.contrib.sessions.models import Session
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .models import Habit, LoginDay, HabitHistory, HabitTarget
from .forms import HabitTargetForm
from datetime import timedelta
import calendar


def home(request):
    return render(request, "habit.html")


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]
        password = request.POST["password"]

        User.objects.create_user(username=username, email=email, password=password)

        return redirect("login")

    return render(request, "register.html")


def user_login(request):

    if request.method == "POST":

        username = request.POST["username"]
        password = request.POST["password"]

        user = authenticate(request, username=username, password=password)

        if user is not None:

            login(request, user)

            if not user.is_superuser:
                LoginDay.objects.get_or_create(user=user, date=timezone.localdate())

            if user.is_superuser:
                return redirect("admin_dashboard")

            return redirect("dashboard")

        return render(request, "login.html", {"error": "Invalid username or password"})

    return render(request, "login.html")


@login_required
def dashboard(request):
    today = timezone.localdate()
    habits = Habit.objects.filter(user=request.user)

    for habit in habits:
        if habit.completed and habit.last_completed_date != today:
            habit.completed = False
            habit.save()

        last_history = (
            HabitHistory.objects.filter(habit=habit).order_by("-date").first()
        )

        if last_history:
            check_date = last_history.date + timedelta(days=1)

            while check_date < today:
                HabitHistory.objects.get_or_create(
                    habit=habit, date=check_date, defaults={"status": "missed"}
                )
                check_date += timedelta(days=1)

    return render(request, "dashboard.html", {"habits": habits})


@login_required
def add_habit(request):
    if request.method == "POST":
        name = request.POST["name"]
        description = request.POST["description"]
        habit_time = request.POST["habit_time"]

        Habit.objects.create(
            user=request.user, name=name, description=description, habit_time=habit_time
        )

        return redirect("dashboard")

    return render(request, "add_habit.html")


@login_required
def delete_habit(request, id):
    habit = get_object_or_404(Habit, id=id, user=request.user)
    habit.delete()
    return redirect("dashboard")


def user_logout(request):
    logout(request)
    return redirect("login")


@login_required
def complete_habit(request, id):
    habit = get_object_or_404(Habit, id=id, user=request.user)

    today = timezone.localdate()

    if not habit.completed:
        habit.completed = True
        habit.completed_count += 1
        habit.last_completed_date = today
        habit.save()

        HabitHistory.objects.update_or_create(
            habit=habit, date=today, defaults={"status": "completed"}
        )

    return redirect("dashboard")


@login_required
def skip_habit(request, id):
    habit = get_object_or_404(Habit, id=id, user=request.user)

    today = timezone.localdate()

    HabitHistory.objects.update_or_create(
        habit=habit, date=today, defaults={"status": "skipped"}
    )

    habit.completed = False
    habit.save()

    return redirect("dashboard")


@login_required
def admin_dashboard(request):

    if not request.user.is_superuser:
        return redirect("home")

    users = User.objects.filter(is_superuser=False)

    for user in users:
        user.total_habits = Habit.objects.filter(user=user).count()

    return render(request, "admin_dashboard.html", {"users": users})


@login_required
def delete_user(request, id):

    if not request.user.is_superuser:
        return redirect("home")

    user = get_object_or_404(User, id=id, is_superuser=False)

    user.delete()

    return redirect("admin_dashboard")


@login_required
def admin_logout(request):

    logout(request)

    return redirect("home")


@login_required
def leaderboard(request):

    users = User.objects.filter(is_superuser=False)

    leaderboard_data = []

    for user in users:

        habits = Habit.objects.filter(user=user)

        total_completed = sum(habit.completed_count for habit in habits)

        login_days = LoginDay.objects.filter(user=user).order_by("-date")

        streak = 0
        today = timezone.localdate()

        for login_day in login_days:

            expected_date = today - timedelta(days=streak)

            if login_day.date == expected_date:
                streak += 1
            else:
                break

        leaderboard_data.append(
            {"user": user, "total_completed": total_completed, "streak": streak}
        )

    leaderboard_data.sort(key=lambda x: x["total_completed"], reverse=True)

    for index, data in enumerate(leaderboard_data, start=1):
        data["rank"] = index

    return render(request, "leaderboard.html", {"leaderboard": leaderboard_data})


@login_required
def edit_habit(request, id):

    habit = get_object_or_404(Habit, id=id, user=request.user)

    if request.method == "POST":

        habit.name = request.POST["name"]
        habit.description = request.POST["description"]
        habit.habit_time = request.POST["habit_time"]

        habit.save()

        return redirect("dashboard")

    return render(request, "edit_habit.html", {"habit": habit})


@login_required
def habit_streak(request, id):
    habit = get_object_or_404(Habit, id=id, user=request.user)

    today = timezone.localdate()

    try:
        year = int(request.GET.get("year", today.year))
        month = int(request.GET.get("month", today.month))
    except ValueError:
        year = today.year
        month = today.month

    if month < 1:
        month = 12
        year -= 1

    if month > 12:
        month = 1
        year += 1

    history = HabitHistory.objects.filter(habit=habit)

    history_map = {item.date: item.status for item in history}

    cal = calendar.Calendar(firstweekday=6)

    weeks = cal.monthdatescalendar(year, month)

    calendar_days = []

    for week in weeks:
        week_data = []

        for date in week:
            week_data.append(
                {
                    "date": date,
                    "status": history_map.get(date),
                    "current_month": date.month == month,
                }
            )

        calendar_days.append(week_data)

    completed_dates = {item.date for item in history if item.status == "completed"}

    current_streak = 0
    check_date = today

    while check_date in completed_dates:
        current_streak += 1
        check_date -= timedelta(days=1)

    return render(
        request,
        "habit_streak.html",
        {
            "habit": habit,
            "calendar_days": calendar_days,
            "current_streak": current_streak,
            "month_name": calendar.month_name[month],
            "year": year,
            "current_month": month,
            "previous_month": month - 1 if month > 1 else 12,
            "previous_year": year if month > 1 else year - 1,
            "next_month": month + 1 if month < 12 else 1,
            "next_year": year if month < 12 else year + 1,
        },
    )


@login_required
def set_target(request, id):
    habit = get_object_or_404(Habit, id=id, user=request.user)

    target = HabitTarget.objects.filter(habit=habit).first()

    if request.method == "POST":

        form = HabitTargetForm(request.POST, instance=target)

        if form.is_valid():

            target = form.save(commit=False)

            target.habit = habit

            if target.start_value is None:
                target.start_value = target.current_value

            target.target_completed = False

            target.save()

            return redirect("habit_graph", id=habit.id)

    else:

        form = HabitTargetForm(instance=target)

    return render(request, "set_target.html", {"form": form, "habit": habit})


@login_required
def habit_graph(request, id):
    habit = get_object_or_404(Habit, id=id, user=request.user)

    today = timezone.localdate()

    target = HabitTarget.objects.filter(habit=habit).first()

    history = HabitHistory.objects.filter(habit=habit).order_by("date")

    completed_dates = {item.date for item in history if item.status == "completed"}

    current_streak = 0
    check_date = today

    while check_date in completed_dates:
        current_streak += 1
        check_date -= timedelta(days=1)

    best_streak = 0
    streak = 0
    previous_date = None

    for date in sorted(completed_dates):
        if previous_date and date == previous_date + timedelta(days=1):
            streak += 1
        else:
            streak = 1

        best_streak = max(best_streak, streak)
        previous_date = date

    habit_age = (today - habit.created_at.date()).days + 1

    completed_count = history.filter(status="completed").count()

    missed_count = history.filter(status="missed").count()

    skipped_count = history.filter(status="skipped").count()

    progress = 0
    goal_type = None
    quote = "Set a target and start your journey."

    if target and target.start_value is not None:

        current = target.current_value
        start = target.start_value
        target_value = target.target_value

        if target_value > start:
            goal_type = "increase"

            if current >= target_value:
                progress = 100
            else:
                progress = ((current - start) / (target_value - start)) * 100

        elif target_value < start:
            goal_type = "decrease"

            if current <= target_value:
                progress = 100
            else:
                progress = ((start - current) / (start - target_value)) * 100

        progress = max(0, min(progress, 100))

        if progress >= 100:
            quote = "🎉 Target achieved! You proved your consistency."
        elif progress >= 80:
            quote = "So close! Finish what you started."
        elif progress >= 60:
            quote = "You're getting stronger every day. Keep pushing."
        elif progress >= 40:
            quote = "You're halfway there. Don't stop now."
        elif progress >= 20:
            quote = "You're building momentum. Keep going."
        else:
            quote = "Every journey starts with a single step. Start today."

    return render(
        request,
        "habit_graph.html",
        {
            "habit": habit,
            "target": target,
            "current_streak": current_streak,
            "best_streak": best_streak,
            "habit_age": habit_age,
            "completed_count": completed_count,
            "missed_count": missed_count,
            "skipped_count": skipped_count,
            "progress": round(progress, 1),
            "goal_type": goal_type,
            "quote": quote,
        },
    )
