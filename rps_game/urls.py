from django.urls import path, include

urlpatterns = [
    path('', include('strategy_checker.urls')),
]
