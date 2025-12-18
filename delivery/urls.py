from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.livreur_dashboard, name='livreur_dashboard'),
    path('<int:delivery_id>/', views.delivery_detail, name='delivery_detail'),
    path('<int:delivery_id>/accept/', views.accept_delivery, name='accept_delivery'),
    path('<int:delivery_id>/refuse/', views.refuse_delivery, name='refuse_delivery'),
    path('<int:delivery_id>/start/', views.start_delivery, name='start_delivery'),
    path('<int:delivery_id>/complete/', views.complete_delivery, name='complete_delivery'),
    path('toggle-availability/', views.toggle_availability, name='toggle_availability'),
]