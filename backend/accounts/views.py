from rest_framework import generics
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.contrib.auth import authenticate
from rest_framework.authtoken.models import Token
from rest_framework.views import APIView
from .serializers import RegisterSerializer, UserSerializer, TutorProfileSerializer, StudentProfileSerializer
from .models import User, TutorProfile, StudentProfile

# --- РЕГИСТРАЦИЯ И ВХОД ---
class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    permission_classes = (AllowAny,)
    serializer_class = RegisterSerializer

class LoginView(APIView):
    permission_classes = (AllowAny,)

    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')
        
        user = authenticate(username=email, password=password)
        
        if user:
            token, _ = Token.objects.get_or_create(user=user)
            return Response({
                'token': token.key,
                'user': UserSerializer(user).data
            })
        return Response({'error': 'Неверный email или пароль'}, status=400)

# --- ПРОФИЛИ ---
class TutorProfileView(APIView):
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        profile, created = TutorProfile.objects.get_or_create(user=request.user)
        serializer = TutorProfileSerializer(profile)
        return Response(serializer.data)

    def put(self, request):
        profile, created = TutorProfile.objects.get_or_create(user=request.user)
        serializer = TutorProfileSerializer(profile, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)

class StudentProfileView(APIView):
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        profile, created = StudentProfile.objects.get_or_create(user=request.user)
        serializer = StudentProfileSerializer(profile)
        return Response(serializer.data)

    def put(self, request):
        profile, created = StudentProfile.objects.get_or_create(user=request.user)
        serializer = StudentProfileSerializer(profile, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)

# --- СПИСОК УЧЕНИКОВ ДЛЯ ПРЕПОДАВАТЕЛЯ ---
class MyStudentsView(APIView):
    permission_classes = (IsAuthenticated,)

    def get(self, request):
        students = StudentProfile.objects.filter(tutor=request.user)
        data = [
            {
                'id': s.user.id, 
                'name': f"{s.user.first_name} {s.user.last_name}".strip() or s.user.email,
                'subject': s.subject or 'Не указан'
            } 
            for s in students
        ]
        return Response(data)