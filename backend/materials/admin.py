from django.contrib import admin
from .models import Material, Assignment, Submission

@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin):
    list_display = ('title', 'tutor', 'created_at')

@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ('material', 'student', 'status', 'created_at')

@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ('assignment', 'submitted_at', 'grade')