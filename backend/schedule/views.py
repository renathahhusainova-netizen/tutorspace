from rest_framework import viewsets, status, serializers
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from datetime import timedelta
from .models import Lesson, ChangeRequest, Notification
from .serializers import LessonSerializer, ChangeRequestSerializer

class LessonViewSet(viewsets.ModelViewSet):
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        # Репетитор видит все свои дела (и занятия, и личные)
        if user.role == 'tutor':
            return Lesson.objects.filter(tutor=user).order_by('starts_at')
        # Ученик видит только занятия, где он указан
        elif user.role == 'student':
            return Lesson.objects.filter(student=user).order_by('starts_at')
        # Админ видит всё
        return Lesson.objects.all().order_by('starts_at')

    def perform_create(self, serializer):
        # Сохраняем занятие, привязывая его к текущему репетитору
        serializer.save(tutor=self.request.user)


class ChangeRequestViewSet(viewsets.ModelViewSet):
    serializer_class = ChangeRequestSerializer
    permission_classes = [IsAuthenticated]
    queryset = ChangeRequest.objects.all()

    def perform_create(self, serializer):
        lesson = serializer.validated_data.get('lesson')
        
        # ПРАВИЛО: Не позднее чем за 1 час до занятия
        time_until_lesson = lesson.starts_at - timezone.now()
        if time_until_lesson < timedelta(hours=1):
            raise serializers.ValidationError("Нельзя запрашивать перенос менее чем за 1 час до занятия.")

        # Сохраняем запрос от имени того, кто нажал кнопку
        change_req = serializer.save(initiator=self.request.user)

        # Отправляем уведомление ВТОРОМУ участнику занятия
        receiver = None
        if self.request.user == lesson.tutor:
            receiver = lesson.student
        elif self.request.user == lesson.student:
            receiver = lesson.tutor

        if receiver:
            Notification.objects.create(
                user=receiver,
                message=f"Запрос на перенос занятия. Причина: {change_req.reason or 'Не указана'}"
            )