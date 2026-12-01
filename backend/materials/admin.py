
from django.contrib import admin
from .models import Material, Assignment, Submission


@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'tutor', 'is_private', 'shared_with_all')
    list_filter = ('is_private', 'shared_with_all')
    search_fields = ('title', 'tutor__email')


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    # Убрали assigned_at, так как такого поля нет в модели
    list_display = ('id', 'material', 'student', 'status') 
    list_filter = ('status',)


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    # Убрали submitted_at по той же причине
    list_display = ('id', 'assignment', 'file') 