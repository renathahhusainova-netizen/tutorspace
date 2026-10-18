from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import LessonViewSet, ChangeRequestViewSet

router = DefaultRouter()
router.register(r'lessons', LessonViewSet, basename='lessons')
router.register(r'change-requests', ChangeRequestViewSet, basename='change-requests')

urlpatterns = [
    path('', include(router.urls)),
]