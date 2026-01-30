from django.shortcuts import render

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from rest_framework.decorators import api_view
from .serializers import ProfessorSerializer, ModuleInstanceSerializer
from .models import Professor, Module, ModuleInstance, Rating
import math

from django.db.models import Avg

# map  custom names to standard codes.
status.HTTP_200_LOGGED_IN = status.HTTP_200_OK           # For successful login (200)
status.HTTP_200_LOGGED_OUT = status.HTTP_200_OK          # For successful logout (200)
status.HTTP_401_WAS_IN = status.HTTP_401_UNAUTHORIZED     # For "already logged in" error (401)
status.HTTP_401_NOT_IN = status.HTTP_401_UNAUTHORIZED     # For "not logged in" error (401)
status.HTTP_400_FOUND_RATING = status.HTTP_400_BAD_REQUEST  # For existing rating error (400)
status.HTTP_404_NO_INSTANCES = status.HTTP_404_NOT_FOUND    # For missing module instances (404)
status.HTTP_200_ARV = status.HTTP_200_OK                  # For successful average rating (200)
# i did the mistake to make up my own and noticed it too late. this is a cheat fix
# i guess i could have fixed it directly in the code but this is what i have
# cheers for understanding

class ModuleInstanceListView(APIView):
    def get(self, request):
        instances = ModuleInstance.objects.all()
        serializer = ModuleInstanceSerializer(instances, many=True)

        return Response(serializer.data)


class RegisterView(APIView):
    def post(self, request):

        # check if user is already logged
        if request.user.is_authenticated:
            return Response({"error": "Already logged in"}, status=status.HTTP_401_WAS_IN)

        username = request.data.get('username')
        email = request.data.get('email')
        password = request.data.get('password')

        if not username or not email or not password:
            return Response({"error": "need username, email and password"}, status=status.HTTP_400_BAD_REQUEST)

        if User.objects.filter(username=username).exists():
            return Response({"error": "Username already used."}, status=status.HTTP_400_BAD_REQUEST)

        user = User.objects.create_user(username=username, email=email, password=password)

        return Response({"message": "User registered. now try to log in."}, status=status.HTTP_201_CREATED)



class LoginView(APIView):
    def post(self, request):

        # check if user is already logged
        if request.user.is_authenticated:
            return Response({"error": "Already logged in"}, status=status.HTTP_401_WAS_IN)

        username = request.data.get('username')
        password = request.data.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return Response({"success": "Login - Done."}, status=status.HTTP_200_LOGGED_IN)
        else:
            return Response({"error": "Invalid login"}, status=status.HTTP_401_UNAUTHORIZED)

class LogoutView(APIView):
    def post(self, request):
        if request.user.is_authenticated:
            logout(request)
            return Response({"message": "Logout - Done."}, status=status.HTTP_200_LOGGED_OUT)
            # return Response({"message": "Logout - Done."})
        else:
            return Response({"error": "Not logged in."}, status=status.HTTP_401_NOT_IN)
            # return Response({"error": "Not logged in."})



class RateProfessorView(APIView):


    def post(self, request):

        # user is authenticated
        if not request.user.is_authenticated:
            return Response({"error": "auth required"}, status=status.HTTP_401_UNAUTHORIZED)


        professor_id = request.data.get('professor_id').upper()
        module_code = request.data.get('module_code').upper()
        year = request.data.get('year')
        semester = request.data.get('semester')
        ratingValue = request.data.get('rating')

        # all required fields
        if not all([professor_id, module_code, year, semester, ratingValue]):
            return Response({"error": "missing fields"}, status=status.HTTP_400_BAD_REQUEST)

        if any(not isinstance(x, int) for x in [year, semester, ratingValue]):
            return Response({"error": "year, semester and rating must be integers"}, status=status.HTTP_400_BAD_REQUEST)

        # Validate rating - 1 to 5
        try:
            ratingValue = int(ratingValue)
            if ratingValue < 1 or ratingValue > 5:
                raise ValueError
        except ValueError:
            return Response({"error": "Rating must be an integer between 1 and 5."},
                            status=status.HTTP_400_BAD_REQUEST)

        try:
            professor = Professor.objects.get(professor_id=professor_id)
            moduleInstance = ModuleInstance.objects.get(module__module_code=module_code,
                                                        year=year,
                                                        semester=semester)
        except Professor.DoesNotExist:
            return Response({"error": "professor not found"}, status=status.HTTP_404_NOT_FOUND)


        except ModuleInstance.DoesNotExist:
            return Response({"error": "module instances not found"}, status=status.HTTP_404_NOT_FOUND)

        instances = ModuleInstance.objects.filter(
            module__module_code=module_code,
            professors__professor_id=professor_id
        )

        if not instances.exists():
            return Response({"error": "No module instances found"}, status=status.HTTP_400_BAD_REQUEST)

        # Check if a rating already exists for this user, professor, and module instance
        try:
            existing_rating = Rating.objects.get(
                user=request.user,
                professor=professor,
                moduleInstance=moduleInstance
            )
            # error if existing rating is found
            return Response({"error": "Rating already exists."}, status=status.HTTP_400_FOUND_RATING)

        except Rating.DoesNotExist:
            # Create a new rating if none exists
            new_rating = Rating.objects.create(
                user=request.user,
                professor=professor,
                moduleInstance=moduleInstance,
                rating=ratingValue
            )
            return Response({
                "message": "Rating submitted",
                "ratingId": new_rating.id,
                "professor_id": professor.professor_id,
                "module_code": module_code,
                "year": year,
                "semester": semester,
                "rating": ratingValue
            }, status=status.HTTP_201_CREATED)


class ProfessorRatingView(APIView):
    # /view/
    def get(self, request):
        professors = Professor.objects.all()
        data = []
        for prof in professors:
            avg = Rating.objects.filter(professor=prof).aggregate(avg_rating=Avg('rating'))['avg_rating']
            if avg is not None:
                # round to nearest integer

                starCount = int(math.ceil(avg))
                stars = '*' * starCount
            else:
                stars = 'No ratings'
            data.append({
                "professor_id": prof.professor_id,
                "name": prof.name,
                "averageRating": stars
            })
        return Response(data)


class AverageRatingView(APIView):
    def get(self, request, professor_id, module_code):
        # get ratings for prof and module
        # # module instances
        # instances = ModuleInstance.objects.filter(module__module_code=module_code, professors__professor_id=professor_id)

        professor_id = professor_id.upper()
        module_code = module_code.upper()

        instances = ModuleInstance.objects.filter(
            module__module_code=module_code,
            professors__professor_id=professor_id
        )

        if not instances.exists():
            return Response({"error": "No module instances found"}, status=status.HTTP_404_NO_INSTANCES)


        avg = Rating.objects.filter(
            professor__professor_id=professor_id,
            moduleInstance__in=instances
        ).aggregate(avg_rating=Avg('rating'))['avg_rating']


        professor = Professor.objects.get(professor_id=professor_id)
        module = Module.objects.get(module_code=module_code)



        if avg is not None:

            stars = '*' * int(math.ceil(avg))
        else:
            stars = 'No ratings'
        return Response({
            "professor_id": professor.professor_id,
            "professor_name": professor.name,
            "module_code": module.module_code,
            "module_name": module.name,
            "averageRating": stars
        }, status=status.HTTP_200_ARV)
