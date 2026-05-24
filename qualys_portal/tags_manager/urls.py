from django.urls import path
from . import views

app_name = 'tags'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('create/', views.create_tag, name='create'),
    path('edit/<int:tag_id>/', views.edit_tag, name='edit'),
    path('delete/<int:tag_id>/', views.delete_tag, name='delete'),
    path('extract/', views.extract_tags, name='extract'),
    path('logs/', views.request_logs, name='logs'),
    path('settings/', views.manage_settings, name='settings'),
]
