from rest_framework import serializers
from .models import Course, Enrollment, Transaction
from django.contrib.auth import get_user_model

User = get_user_model()

class CourseSerializer(serializers.ModelSerializer):
    instructor = serializers.StringRelatedField(read_only=True)
    class Meta:
        model = Course
        fields = "__all__"
        read_only_fields = ("status","instructor","created_at","updated_at")

class CourseCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = ("title","description","duration","fee","category")

class EnrollmentSerializer(serializers.ModelSerializer):
    student = serializers.StringRelatedField(read_only=True)
    course = CourseSerializer(read_only=True)
    class Meta:
        model = Enrollment
        fields = "__all__"
        read_only_fields = ("student","enrolled_at")

class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = "__all__"
        read_only_fields = ("txn_id","created_at")
