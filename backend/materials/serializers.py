from rest_framework import serializers
from .models import Material, Assignment, Submission
from accounts.serializers import UserSerializer
import os

class MaterialSerializer(serializers.ModelSerializer):
    class Meta:
        model = Material
        fields = ['id', 'title', 'file', 'created_at']
        read_only_fields = ['tutor']


class SubmissionSerializer(serializers.ModelSerializer):
    student_name = serializers.SerializerMethodField()
    original_filename = serializers.SerializerMethodField()

    class Meta:
        model = Submission
        fields = ['id', 'file', 'submitted_at', 'grade', 'comment', 'student_name', 'original_filename']
        read_only_fields = ['grade', 'comment']

    def get_student_name(self, obj):
        return f"{obj.assignment.student.last_name}{obj.assignment.student.first_name}"

    def get_original_filename(self, obj):
        return os.path.basename(obj.file.name)


class AssignmentSerializer(serializers.ModelSerializer):
    material_title = serializers.CharField(source='material.title', read_only=True)
    student = UserSerializer(read_only=True)
    student_email = serializers.EmailField(write_only=True, required=False)
    submissions = SubmissionSerializer(many=True, read_only=True)

    class Meta:
        model = Assignment
        fields = ['id', 'material', 'material_title', 'student', 'student_email', 'status', 'created_at', 'submissions']
        read_only_fields = ['status']

    def create(self, validated_data):
        student_email = validated_data.pop('student_email', None)
        if student_email:
            from accounts.models import User
            try:
                student = User.objects.get(email=student_email, role='student')
                validated_data['student'] = student
            except User.DoesNotExist:
                raise serializers.ValidationError({"student_email": "Ученик не найден"})
        return Assignment.objects.create(**validated_data)
        