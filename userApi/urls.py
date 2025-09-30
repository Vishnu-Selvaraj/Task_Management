from django.urls import path
from . import views

urlpatterns = [
    path('signup',views.user_signup,name='userSignup'),
    path('login', views.user_login, name='userLogin'),
    path('tasks', views.get_all_tasks, name='getAllTasks'),
    path('tasks/<int:id>/', views.update_status, name='updateTask'),

    #view completion report
    path('tasks/<int:id>/report', views.get_completion_report, name='getCompletionReport'),


]
