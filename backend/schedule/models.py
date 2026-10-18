from django.db import models
from django.conf import settings

class Lesson(models.Model):
    TYPE_CHOICES = [
        ('lesson', 'Занятие с учеником'),
        ('personal', 'Личное дело'),
    ]
    
    STATUS_CHOICES = [
        ('scheduled', 'Запланировано'),
        ('cancelled', 'Отменено'),
        ('completed', 'Завершено'),
    ]

    # Кто из репетиторов создал
    tutor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='tutor_lessons')
    
    # К какому ученику привязано (может быть пустым, если это личное дело)
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='student_lessons', null=True, blank=True)
    
    # Данные самого события
    title = models.CharField(max_length=255, blank=True, null=True) # Название (нужно только для личных дел)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='lesson')
    starts_at = models.DateTimeField() # Время начала
    ends_at = models.DateTimeField()   # Время окончания
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='scheduled')
    meeting_link = models.URLField(blank=True, null=True) # Ссылка на Zoom/Meet

    def __str__(self):
        if self.type == 'personal':
            return f"Личное: {self.title} ({self.tutor.email})"
        return f"Занятие: {self.tutor.email} и {self.student.email}"


# ==========================================
# НОВЫЕ МОДЕЛИ (ДОБАВЛЕНЫ СЮДА)
# ==========================================

class ChangeRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Ожидает ответа'),
        ('accepted', 'Принят'),
        ('rejected', 'Отклонен'),
    ]
    
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='change_requests')
    initiator = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='initiated_requests')
    new_starts_at = models.DateTimeField(null=True, blank=True)
    reason = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Запрос на изменение {self.lesson.id} от {self.initiator.email}"

class Notification(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    message = models.CharField(max_length=255)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Уведомление для {self.user.email}: {self.message}"
