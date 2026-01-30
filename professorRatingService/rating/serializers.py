from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Professor, Module, ModuleInstance, Rating

class ProfessorSerializer(serializers.ModelSerializer):
    # professors be like serialised

    class Meta:
        model = Professor
        fields = ['professor_id', 'name']

class ModuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Module
        fields = ['module_code', 'name']

class ModuleInstanceSerializer(serializers.ModelSerializer):


    module_code = serializers.CharField(source='module.module_code')
    moduleName = serializers.CharField(source='module.name')
    professors = ProfessorSerializer(many=True, read_only=True)
    # professors = ProfessorSerializer()

    class Meta:
        model = ModuleInstance
        fields = ['module_code', 'moduleName', 'year', 'semester', 'professors']

class RatingSerializer(serializers.ModelSerializer):
    # Ratings lol
    class Meta:
        model = Rating


        fields = ['id', 'user', 'professor', 'moduleInstance', 'rating', 'createdAt']
