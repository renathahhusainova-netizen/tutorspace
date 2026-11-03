from django.db import models
from django.conf import settings

class Material(models.Model):
    # Кто загрузил файл
    tutor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='materials')
    
    title = models.CharField(max_length=255) # Название материала (например, "Домашнее задание. Математика")
    file = models.FileField(upload_to='materials/') # Сам файл
    created_at = models.DateTimeField(auto_now_add=True)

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