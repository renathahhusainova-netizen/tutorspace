from django.contrib.auth.models import AbstractUser
from django.db import models
from django.conf import settings

class User(AbstractUser):
    ROLE_CHOICES = [
        ('tutor', 'Репетитор'),
        ('student', 'Ученик'),
        ('admin', 'Администратор'),
    ]
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
    email = models.EmailField(unique=True)

    def __str__(self):
        return f"{self.email} ({self.get_role_display()})"


# ==========================================
# НОВАЯ МОДЕЛЬ ПРОФИЛЯ РЕПЕТИТОРА
# ==========================================

class TutorProfile(models.Model):
    DURATION_CHOICES = [
        (45, '45 минут (1 академ. час)'),
        (60, '60 минут (1 астрономический час)'),
        (90, '90 минут (2 академ. часа)'),
    ]
    # Связываем профиль с пользователем (один к одному)
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='tutor_profile')
    lesson_duration = models.IntegerField(choices=DURATION_CHOICES, default=60)
    
    def __str__(self):
        return f"Профиль репетитора: {self.user.email}"