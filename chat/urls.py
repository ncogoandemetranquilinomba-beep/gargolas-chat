
from django.urls import path
from . import views

urlpatterns = [
    path('', views.landing, name='home'),
    path('app/', views.index, name='app'),
    path('mock_upload/', views.mock_upload, name='mock_upload'),
    path('upload_status/', views.upload_status, name='upload_status'),
    path('update_profile/', views.update_profile, name='update_profile'),
    path('upload_audio/', views.upload_audio, name='upload_audio'),
    path('api/users/', views.get_users, name='get_users'),
    path('api/admin/create_room/', views.admin_create_room, name='admin_create_room'),
    path('api/admin/delete_user/', views.admin_delete_user, name='admin_delete_user'),
    path('api/admin/room_action/', views.admin_room_action, name='admin_room_action'),
    path('api/login/', views.login_api, name='login_api'),
    path('api/history/', views.api_history, name='api_history'),
]
