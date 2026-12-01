from django.db import models
from django.conf import settings
from accounts.models import User # Предполагаем, что модель User лежит в accounts

class Material(models.Model):
    tutor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='materials', limit_choices_to={'role': 'tutor'})
    title = models.CharField(max_length=255)
    file = models.FileField(upload_to='library/%Y/%m/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    # Настройки доступа
    is_private = models.BooleanField(default=True)
    shared_with_all = models.BooleanField(default=False)
    shared_with = models.ManyToManyField(User, blank=True, related_name='shared_materials', limit_choices_to={'role': 'student'})

    class Meta:
        ordering = ['-uploaded_at']

    def __str__(self):
        return self.title
class Assignment(models.Model):
    STATUS_CHOICES = [
        ('assigned', 'Выдано'),
        ('submitted', 'Сдано на проверку'),
        ('checked', 'Проверено'),
    ]
    
    # Какой материал выдан
    material = models.ForeignKey(Material, on_delete=models.CASCADE, related_name='assignments')
    # Кому выдан (ученик)
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='assignments')
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='assigned')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Задание: {self.material.title} для {self.student.email}"

class Submission(models.Model):
    # К какому заданию привязана сдача
    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name='submissions')
    
    # Сданный файл
    file = models.FileField(upload_to='submissions/')
    submitted_at = models.DateTimeField(auto_now_add=True)
    
    # Оценка и комментарий от репетитора
    grade = models.IntegerField(null=True, blank=True)
    comment = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Сдача по заданию {self.assignment.id}"