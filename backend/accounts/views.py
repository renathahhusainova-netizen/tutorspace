from rest_framework import generics
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.contrib.auth import authenticate
from rest_framework.authtoken.models import Token
from rest_framework.views import APIView
from .serializers import RegisterSerializer, UserSerializer, TutorProfileSerializer, StudentProfileSerializer
from .models import User, TutorProfile, StudentProfile
from rest_framework import viewsets, filters, permissions
from django.contrib.auth import get_user_model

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
    def post(self, request):
        """Добавление ученика к преподавателю"""
        student_id = request.data.get('student_id')
        
        if not student_id:
            return Response({'error': 'student_id обязателен'}, status=400)

        try:
            student_user = User.objects.get(id=student_id, role='student')
        except User.DoesNotExist:
            return Response({'error': 'Ученик не найден'}, status=404)

        # Проверяем, не добавлен ли ученик уже
        if StudentProfile.objects.filter(tutor=request.user, user=student_user).exists():
            return Response({'error': 'Этот ученик уже в вашем списке'}, status=400)

        # Создаем профиль ученика и привязываем к текущему преподавателю
        StudentProfile.objects.create(
            user=student_user,
            tutor=request.user
        )

        return Response({'message': 'Ученик успешно добавлен'}, status=201)
User = get_user_model()

class StudentSearchViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ViewSet для поиска учеников по имени/фамилии/email.
    Используется на странице "Добавить ученика".
    """
    queryset = User.objects.filter(role='student')
    serializer_class = UserSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['first_name', 'last_name', 'email']
    permission_classes = [permissions.IsAuthenticated] 