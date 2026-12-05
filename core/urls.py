from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("register/",views.register,name="register"),
path("login/", views.user_login, name="login"),
path("dashboard/", views.dashboard, name="dashboard"),
path("logout/", views.user_logout, name="logout"),
    path("profile/",views.profile_setup,name="profile_setup"),
path("lesson/<int:lesson_id>/",views.lesson_detail,name="lesson_detail"),
path("learning-path/",views.learning_path,name="learning_path"),
    path("lesson/<int:lesson_id>/start/",views.start_lesson,name="start_lesson"),
path("lesson/<int:lesson_id>/assessment/", views.take_assessment,name="take_assessment"),
path("lesson/<int:lesson_id>/end-session/",views.end_learning_session,name="end_learning_session"),
]