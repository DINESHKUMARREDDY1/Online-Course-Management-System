from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    # Roles: 'admin' (is_staff), 'instructor', 'student'
    ROLE_CHOICES = (
        ("student", "Student"),
        ("instructor", "Instructor"),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="student")

    def is_instructor(self):
        return self.role == "instructor"

    def is_student(self):
        return self.role == "student"
