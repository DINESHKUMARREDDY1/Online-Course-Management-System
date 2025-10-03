

from django.db import models
from django.conf import settings
import uuid

User = settings.AUTH_USER_MODEL

class Course(models.Model):
    STATUS = (("pending", "Pending"), ("approved", "Approved"), ("rejected", "Rejected"))
    title = models.CharField(max_length=255)
    description = models.TextField()
    duration = models.CharField(max_length=100)  # e.g. "10h"
    fee = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    category = models.CharField(max_length=100, blank=True)
    instructor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="courses")
    status = models.CharField(max_length=20, choices=STATUS, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    # Additional fields: image, syllabus, etc.

    def __str__(self):
        return self.title

class Enrollment(models.Model):
    PROGRESS = (("not_started","Not Started"),("in_progress","In Progress"),("completed","Completed"))
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="enrollments")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="enrollments")
    enrolled_at = models.DateTimeField(auto_now_add=True)
    progress = models.CharField(max_length=20, choices=PROGRESS, default="not_started")
    active = models.BooleanField(default=True)

    class Meta:
        unique_together = ("student", "course")

class Transaction(models.Model):
    STATUS = (("success", "Success"), ("failed", "Failed"), ("pending", "Pending"))
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    txn_id = models.CharField(max_length=64, unique=True, editable=False)
    enrollment = models.OneToOneField(
        "Enrollment", null=True, blank=True, on_delete=models.SET_NULL, related_name="transaction"
    )
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.txn_id:
            self.txn_id = f"TXN-{uuid.uuid4().hex[:12].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.txn_id} | {self.amount} | {self.status}"
