"""
URL patterns for the game app.
"""
from django.urls import path
from . import views

app_name = 'game'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('select/', views.level_select_view, name='level_select'),
    path('calibrate/', views.calibration_view, name='calibration'),
    path('play/<str:mode>/<str:level>/', views.play_view, name='play'),
    path('dev/', views.admin_panel_view, name='admin_panel'),
    path('dev/upload/', views.upload_element_image, name='upload_element'),
    path('dev/upload-asset/', views.upload_asset_image, name='upload_asset'),
    path('dev/delete/<int:pk>/', views.delete_element_image, name='delete_element'),
    path('dev/delete-asset/<int:pk>/', views.delete_asset_image, name='delete_asset'),
]
