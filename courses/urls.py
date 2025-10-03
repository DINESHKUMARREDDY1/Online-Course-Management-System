from django.urls import path
from .views import (InstructorCourseCreateView, InstructorCourseUpdateDeleteView,
                    admin_approve_course, admin_reports,
                    CourseListView, EnrollView, UpdateProgressView)

urlpatterns = [
    path("courses/", CourseListView.as_view(), name="course-list"),
    path("instructor/courses/create/", InstructorCourseCreateView.as_view(), name="instructor-course-create"),
    path("instructor/courses/<int:pk>/", InstructorCourseUpdateDeleteView.as_view(), name="instructor-course-rud"),
    path("admin/courses/<int:pk>/action/", admin_approve_course, name="admin-approve"),
    path("admin/reports/", admin_reports, name="admin-reports"),
    path("student/enroll/", EnrollView.as_view(), name="student-enroll"),
    path("student/enrollment/<int:pk>/", UpdateProgressView.as_view(), name="enrollment-update"),
]
