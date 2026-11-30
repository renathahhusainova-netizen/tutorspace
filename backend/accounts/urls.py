from django.urls import path
from .views import RegisterView, LoginView, TutorProfileView, StudentProfileView, MyStudentsView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('tutor-profile/', TutorProfileView.as_view(), name='tutor-profile'),
    path('student-profile/', StudentProfileView.as_view(), name='student-profile'),
    path('my-students/', MyStudentsView.as_view(), name='my-students'),
]