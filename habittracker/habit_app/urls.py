from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("register/", views.register, name="register"),
    path("login/", views.user_login, name="login"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("add_habit/", views.add_habit, name="add_habit"),
    path("delete_habit/<int:id>/", views.delete_habit, name="delete_habit"),
    path("edit_habit/<int:id>/", views.edit_habit, name="edit_habit"),
    path("logout/", views.user_logout, name="logout"),
    path("complete_habit/<int:id>/", views.complete_habit, name="complete_habit"),
    path("admin_dashboard/", views.admin_dashboard, name="admin_dashboard"),
    path("delete_user/<int:id>/", views.delete_user, name="delete_user"),
    path("admin_logout/", views.admin_logout, name="admin_logout"),
    path("leaderboard/", views.leaderboard, name="leaderboard"),
    path("habit_streak/<int:id>/", views.habit_streak, name="habit_streak"),
    path("skip_habit/<int:id>/", views.skip_habit, name="skip_habit"),
    path("set_target/<int:id>/", views.set_target, name="set_target"),
    path("habit_graph/<int:id>/", views.habit_graph, name="habit_graph"),
]
