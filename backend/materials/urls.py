from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MaterialViewSet, AssignmentViewSet

router = DefaultRouter()
router.register(r'materials', MaterialViewSet, basename='materials')
router.register(r'assignments', AssignmentViewSet, basename='assignments')

urlpatterns = [
    path('', include(router.urls)),
]