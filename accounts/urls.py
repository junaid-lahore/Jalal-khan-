from django.urls import path
from .views import LoginAPI, SignupView,logout_view   # <-- SignupView ko import karo
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

urlpatterns = [
    # path('api/signup/', SignupView.as_view(), name='signup'),          # <-- Signup route yahan add karo
    # path('api/login/', LoginAPI.as_view(), name='login'),
    # path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('',views.index,name='index'),
    
]

