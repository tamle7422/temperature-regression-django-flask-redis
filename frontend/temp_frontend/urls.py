from django.urls import path, include

urlpatterns = [
    path('', include('temp_frontend.apps.predictions.urls')),
]