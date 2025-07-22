from django.urls import path
from .views import LoginAPI, SignupView   # <-- SignupView ko import karo
from rest_framework_simplejwt.views import TokenRefreshView

urlpatterns = [
    path('api/signup/', SignupView.as_view(), name='signup'),          # <-- Signup route yahan add karo
    path('api/login/', LoginAPI.as_view(), name='login'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]
