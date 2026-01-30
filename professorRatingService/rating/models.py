from django.db import models
from django.contrib.auth.models import User

class Professor(models.Model):
    # professorId = models.CharField()
    professor_id = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=255)

    def __str__(self):
        return f"{self.professor_id}: {self.name}"

class Module(models.Model):
    # fancier fancier?
    module_code = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=255)

    def __str__(self):
        return f"{self.module_code} - {self.name}"

class ModuleInstance(models.Model):
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='instances')
    
    year = models.IntegerField()
    semester = models.IntegerField()
    
    professors = models.ManyToManyField(Professor, related_name='moduleInstances')

    def __str__(self):
        return f"{self.module.module_code} ({self.year}, Sem {self.semester})"

class Rating(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ratings')
    professor = models.ForeignKey(Professor, on_delete=models.CASCADE, related_name='ratings')
    moduleInstance = models.ForeignKey(ModuleInstance, on_delete=models.CASCADE, related_name='ratings')
    
    rating = models.IntegerField()  # 1 ato 5
    createdAt = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Rating by {self.user.username} for {self.professor.professor_id} in {self.moduleInstance}: {self.rating}."
