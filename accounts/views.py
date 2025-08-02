from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate, get_user_model
from rest_framework_simplejwt.tokens import RefreshToken
from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages

User = get_user_model()

# Login API
class LoginAPI(APIView):
    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')

        user = authenticate(request, email=email, password=password)

        if user is not None:
            refresh = RefreshToken.for_user(user)
            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'message': 'Login successful'
            }, status=status.HTTP_200_OK)
        else:
            return Response({
                'error': 'Invalid email or password'
            }, status=status.HTTP_401_UNAUTHORIZED)

# Signup API
class SignupView(APIView):
    def post(self, request):
        data = request.data

        required_fields = ['name', 'email', 'password']
        for field in required_fields:
            if field not in data:
                return Response({'error': f'{field} is required'}, status=400)

        if User.objects.filter(email=data['email']).exists():
            return Response({'error': 'User with this email already exists'}, status=400)

        try:
            user = User.objects.create_user(
                name=data['name'],
                email=data['email'],
                password=data['password']
            )
            return Response({'message': 'User created successfully'}, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({'error': str(e)}, status=500)
def index(request):
    return render(request,'index.html')

def register_view(request):
    if request.method == 'POST':
        name = request.POST['name']
        email = request.POST['email']
        password = request.POST['password']
        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already taken!')
        else:
            user = User.objects.create_user(name=name, email=email,password=password)
            messages.success(request, 'Registration successful!')
            login(request,user)
            return redirect('/')
    return render(request, 'register.html')

def login_view(request):
    if request.method == 'POST':
        email = request.POST['email']
        password = request.POST['password']
        user = authenticate(request, email=email, password=password)
        if user:
            login(request, user)
            return redirect('/')  # Home ya dashboard
        else:
            messages.error(request, 'Invalid credentials!')
    return render(request, 'login.html')

def logout_view(request):
    logout(request)
    return redirect('login')