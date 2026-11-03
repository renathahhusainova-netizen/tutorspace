from django.contrib import admin
from .models import Lesson

@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ('id', 'type', 'tutor', 'student', 'starts_at', 'status')
    list_filter = ('type', 'status')
    search_fields = ('tutor__email', 'student__email', 'title')