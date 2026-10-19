from rest_framework import serializers
from .models import Lesson, ChangeRequest, Notification
from accounts.serializers import UserSerializer

class LessonSerializer(serializers.ModelSerializer):
    student = UserSerializer(read_only=True)
    student_email = serializers.EmailField(write_only=True, required=False)

    class Meta:
        model = Lesson
        fields = ['id', 'tutor', 'student', 'student_email', 'title', 'type', 'starts_at', 'ends_at', 'status', 'meeting_link']
        read_only_fields = ['tutor']

    def create(self, validated_data):
        # Ищем ученика по email, если он передан
        student_email = validated_data.pop('student_email', None)
        if student_email:
            from accounts.models import User
            try:
                student = User.objects.get(email=student_email, role='student')
                validated_data['student'] = student
            except User.DoesNotExist:
                raise serializers.ValidationError({"student_email": "Ученик с таким email не найден"})
        
        # Время окончания можно рассчитать автоматически, если передать только начало
        # Но пока оставим как есть (фронт передаст оба)
        
        return Lesson.objects.create(tutor=self.context['request'].user, **validated_data)

class ChangeRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChangeRequest
        fields = ['id', 'lesson', 'initiator', 'new_starts_at', 'reason', 'status', 'created_at']
        read_only_fields = ['initiator', 'status', 'created_at']