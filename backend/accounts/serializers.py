from rest_framework import serializers
from .models import User, TutorProfile, StudentProfile

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['email', 'password', 'first_name', 'last_name', 'role']

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['email'],
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
            role=validated_data.get('role', 'student')
        )
        return user

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'email', 'first_name', 'last_name', 'role']


# ==========================================
# ДОБАВЛЯЕМ СЕРИАЛИЗАТОРЫ ПРОФИЛЕЙ
# ==========================================

class TutorProfileSerializer(serializers.ModelSerializer):
    # Явно указываем photo, чтобы DRF знал, что это файл
    photo = serializers.ImageField(required=False, allow_null=True)
    
    class Meta:
        model = TutorProfile
        exclude = ['user'] 

    def update(self, instance, validated_data):
        # Стандартный update отлично работает с ImageField через FormData
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance

class StudentProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentProfile
        exclude = ['user'] # Все поля, кроме user (он берется из токена)