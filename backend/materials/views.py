from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Material, Assignment, Submission
from .serializers import MaterialSerializer, AssignmentSerializer, SubmissionSerializer
import os

class MaterialViewSet(viewsets.ModelViewSet):
    serializer_class = MaterialSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Material.objects.filter(tutor=self.request.user)

    def perform_create(self, serializer):
        serializer.save(tutor=self.request.user)


class AssignmentViewSet(viewsets.ModelViewSet):
    serializer_class = AssignmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'tutor':
            return Assignment.objects.filter(material__tutor=user)
        return Assignment.objects.filter(student=user)

    # Кастомный метод для сдачи работы (POST /api/materials/assignments/{id}/submit/)
    @action(detail=True, methods=['post'])
    def submit(self, request, pk=None):
        assignment = self.get_object()
        
        # Проверяем, что сдает именно ученик, которому выдали
        if request.user != assignment.student:
            return Response({"error": "Вы не можете сдать это задание"}, status=status.HTTP_403_FORBIDDEN)
            
        if 'file' not in request.FILES:
            return Response({"error": "Файл не прикреплен"}, status=status.HTTP_400_BAD_REQUEST)

        file = request.FILES['file']
        
        # МАГИЯ ПЕРЕИМЕНОВАНИЯ (домашнее_задание_ИвановИИ.pdf)
        original_name = file.name
        name, ext = os.path.splitext(original_name)
        
        student = assignment.student
        new_name = f"{name}.{student.last_name}{student.first_name}{ext}"
        file.name = new_name

        # Сохраняем сдачу
        submission = Submission.objects.create(
            assignment=assignment,
            file=file
        )
        
        # Меняем статус задания
        assignment.status = 'submitted'
        assignment.save()

        return Response({"message": "Работа сдана", "filename": new_name}, status=status.HTTP_201_CREATED)