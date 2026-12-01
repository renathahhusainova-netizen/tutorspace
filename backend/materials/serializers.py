from rest_framework import serializers
from .models import Material, Assignment, Submission
from accounts.serializers import UserSerializer
from accounts.models import User
import os


class MaterialSerializer(serializers.ModelSerializer):
    # Для отображения списка учеников, которым открыт доступ
    shared_with_details = serializers.SerializerMethodField(read_only=True)
    
    # Поле для приема ID учеников при создании/обновлении
    shared_with_ids = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.filter(role='student'), 
        many=True, 
        write_only=True, 
        required=False,
        source='shared_with'
    )

    class Meta:
        model = Material
        fields = [
            'id', 'tutor', 'title', 'file', 'uploaded_at', 
            'is_private', 'shared_with_all', 'shared_with_details', 'shared_with_ids'
        ]
        read_only_fields = ['tutor', 'uploaded_at']

    def get_shared_with_details(self, obj):
        """Возвращаем минимальную информацию об учениках для фронтенда"""
        from accounts.serializers import UserSerializer
        return UserSerializer(obj.shared_with.all(), many=True).data

    def create(self, validated_data):
        # Извлекаем shared_with из данных, чтобы обработать отдельно
        shared_with = validated_data.pop('shared_with', [])
        
        # Удаляем tutor из validated_data, если он там есть, 
        # чтобы избежать дублирования при передаче в create()
        validated_data.pop('tutor', None) 
        
        # Создаем объект, явно указывая текущего пользователя как tutor
        instance = Material.objects.create(
            tutor=self.context['request'].user, 
            **validated_data
        )
        
        # Привязываем учеников через ManyToMany поле
        instance.shared_with.set(shared_with)
        return instance

    def update(self, instance, validated_data):
        shared_with = validated_data.pop('shared_with', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        
        if shared_with is not None:
            instance.shared_with.set(shared_with)
            
        return instance


class AssignmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Assignment
        fields = '__all__'

class SubmissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Submission
        fields = '__all__'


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
        