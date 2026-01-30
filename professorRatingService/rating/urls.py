from django.urls import path
from .views import RegisterView, LoginView, LogoutView, ModuleInstanceListView, ProfessorRatingView, AverageRatingView, RateProfessorView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('list/', ModuleInstanceListView.as_view(), name='module_instance_list'),
    path('view/', ProfessorRatingView.as_view(), name='professor_rating_view'),
    path('average/<str:professor_id>/<str:module_code>/', AverageRatingView.as_view(), name='average_rating'),
    path('rate/', RateProfessorView.as_view(), name='rate_professor'),
]
