from django.urls import path
from . import views

app_name = 'municipalityapp'   # <-- important for {% url 'municipalityapp:...' %}

urlpatterns = [
    path('home/', views.home_view, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('complaint/create/', views.complaint_create_view, name='complaint_create'),
    path('complaint/<int:complaint_id>/assign/', views.assign_worker_view, name='assign_worker'),
    #  path('admin/dashboard/', views.worker_submit_complaint_view, name='admin_dashboard'),
    # path('admin/dashboard/', views.admin_dashboard_view, name='admin_dashboard'),
    # path('worker/dashboard/', views.worker_dashboard_view, name='worker_dashboard'),

    path('admin_dashboard/', views.admin_dashboard_view, name='admin_dashboard'),
    path('worker_dashboard/', views.worker_dashboard_view, name='worker_dashboard'),
    path('submit_complaint/', views.worker_submit_complaint_view, name='submit_complaint'),
    path('worker_finish/<int:complaint_id>/', views.worker_finish_view, name='worker_finish'),
]
