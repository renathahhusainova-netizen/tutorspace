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


class TutorProfile(models.Model):
    DURATION_CHOICES = [
        (45, '45 минут (1 академ. час)'),
        (60, '60 минут (1 астрономический час)'),
        (90, '90 минут (2 академ. часа)'),
    ]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='tutor_profile')
    
    photo = models.ImageField(upload_to='profiles/%Y/%m/', null=True, blank=True)
    country_code = models.CharField(max_length=5, blank=True, default='') # RU, KZ, BY...
    region_id = models.CharField(max_length=50, blank=True, default='') # ID региона из JS базы
    city = models.CharField(max_length=100, blank=True, default='')
    timezone = models.CharField(max_length=50, blank=True, default='')

    birth_date = models.CharField(max_length=50, blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    timezone = models.CharField(max_length=50, blank=True, null=True)
    experience = models.CharField(max_length=255, blank=True, null=True)
    specialization = models.CharField(max_length=255, blank=True, null=True)
    work_experience = models.CharField(max_length=255, blank=True, null=True)
    
    subjects = models.TextField(blank=True, null=True)
    conditions = models.TextField(blank=True, null=True)
    bio = models.TextField(blank=True, null=True)
    
    price = models.CharField(max_length=50, blank=True, null=True)
    lesson_duration = models.IntegerField(choices=DURATION_CHOICES, default=60)
    is_published = models.BooleanField(default=False)

    def __str__(self):
        return f"Профиль репетитора: {self.user.email}"


class StudentProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='student_profile')
    tutor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='my_students')
    
    birth_date = models.CharField(max_length=50, blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    timezone = models.CharField(max_length=50, blank=True, null=True)
    grade = models.CharField(max_length=50, blank=True, null=True)
    subject = models.CharField(max_length=100, blank=True, null=True)
    goal = models.TextField(blank=True, null=True)
    
    phone = models.CharField(max_length=50, blank=True, null=True)
    messengers = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"Профиль ученика: {self.user.email}"