from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('predict/', views.predict, name='predict'),
    path('suggest/', views.suggest, name='suggest'),
    path('get-specialist/', views.get_specialist, name='get_specialist'),
    path('who-updates/', views.who_updates, name='who_updates'),
]