from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import RegisterView, LoginView, TutorProfileView, StudentProfileView, MyStudentsView, StudentSearchViewSet


router = DefaultRouter()

urlpatterns = [
     path('', include(router.urls)),
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('tutor-profile/', TutorProfileView.as_view(), name='tutor-profile'),
    path('student-profile/', StudentProfileView.as_view(), name='student-profile'),
    path('my-students/', MyStudentsView.as_view(), name='my-students'),
    path('users/', StudentSearchViewSet.as_view({'get': 'list'}), name='user-search'),
]