from django.shortcuts import render

import logging
from rest_framework import generics, status, permissions
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from django.db.models import Count, Sum, Q, F
from .models import Course, Enrollment, Transaction
from .serializers import CourseSerializer, CourseCreateSerializer, EnrollmentSerializer, TransactionSerializer
from .permissions import IsInstructor, IsAdmin, IsStudent

logger = logging.getLogger("courses")

# Instructor endpoints
class InstructorCourseCreateView(generics.CreateAPIView):
    serializer_class = CourseCreateSerializer
    permission_classes = [IsInstructor]

    def perform_create(self, serializer):
        course = serializer.save(instructor=self.request.user, status="pending")
        logger.info(f"Course created (pending): {course.title} by {self.request.user.username}")

class InstructorCourseUpdateDeleteView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [IsInstructor]

    def get_queryset(self):
        # instructors can operate only on their own course
        return Course.objects.filter(instructor=self.request.user)

    def perform_update(self, serializer):
        course = serializer.save()
        logger.info(f"Course updated: {course.title} by {self.request.user.username}")

    def perform_destroy(self, instance):
        logger.info(f"Course deleted: {instance.title} by {self.request.user.username}")
        instance.delete()

# Admin endpoints: approve / reject courses, analytics
@api_view(["POST"])
@permission_classes([IsAdmin])
def admin_approve_course(request, pk):
    try:
        course = Course.objects.get(pk=pk)
    except Course.DoesNotExist:
        return Response({"detail":"Not found"}, status=status.HTTP_404_NOT_FOUND)
    action = request.data.get("action")
    if action not in ("approve","reject"):
        return Response({"detail":"action must be 'approve' or 'reject'"}, status=400)
    course.status = "approved" if action=="approve" else "rejected"
    course.save()
    logger.info(f"Admin {request.user.username} set course {course.title} -> {course.status}")
    return Response(CourseSerializer(course).data)

@api_view(["GET"])
@permission_classes([IsAdmin])
def admin_reports(request):
    # number of students per course, revenue per course, active vs completed
    courses = Course.objects.filter(status="approved").annotate(
        students_enrolled=Count("enrollments__student", distinct=True),
        revenue=Sum("enrollments__transaction__amount"),
        active_enrollments=Count("enrollments", filter=Q(enrollments__active=True)),
        completed_enrollments=Count("enrollments", filter=Q(enrollments__progress="completed"))
    ).values("id","title","students_enrolled","revenue","active_enrollments","completed_enrollments")
    return Response(list(courses))

# Student endpoints
class CourseListView(generics.ListAPIView):
    queryset = Course.objects.filter(status="approved")
    serializer_class = CourseSerializer
    permission_classes = [permissions.AllowAny]  # viewing available courses is open

class EnrollView(generics.CreateAPIView):
    serializer_class = EnrollmentSerializer
    permission_classes = [IsStudent]

    def create(self, request, *args, **kwargs):
        course_id = request.data.get("course_id")
        try:
            course = Course.objects.get(pk=course_id, status="approved")
        except Course.DoesNotExist:
            return Response({"detail":"Course not available for enrollment"}, status=400)
        # create enrollment if not exists
        enrollment, created = Enrollment.objects.get_or_create(student=request.user, course=course)
        if not created:
            return Response({"detail":"Already enrolled"}, status=400)
        # simulate payment
        txn = Transaction.objects.create(
            txn_id=f"TXN-{enrollment.id}-{course.id}",
            enrollment=enrollment,
            amount=course.fee,
            status="success" if course.fee == 0 or True else "pending"  # simulate success
        )
        enrollment.save()
        logger.info(f"{request.user.username} enrolled in {course.title} txn={txn.txn_id}")
        return Response({
            "enrollment": EnrollmentSerializer(enrollment).data,
            "transaction": TransactionSerializer(txn).data
        }, status=201)

class UpdateProgressView(generics.UpdateAPIView):
    serializer_class = EnrollmentSerializer
    permission_classes = [IsStudent]
    queryset = Enrollment.objects.all()
    lookup_field = "pk"

    def get_queryset(self):
        return Enrollment.objects.filter(student=self.request.user)
