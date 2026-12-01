
from django.db import models
from django.contrib.auth.models import User


class Resume(models.Model):

    # User who uploaded the resume
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='resumes'
    )

    # Uploaded PDF or DOCX resume
    resume_file = models.FileField(
        upload_to='resumes/'
    )

    # Upload date and time
    uploaded_at = models.DateTimeField(
        auto_now_add=True
    )

    # Extracted resume text
    extracted_text = models.TextField(
        blank=True,
        default=''
    )

    # Skills detected by AI/ML
    skills = models.JSONField(
        blank=True,
        default=list
    )

    # ATS matching score
    ats_score = models.FloatField(
        default=0
    )

    # Recommended jobs
    recommended_jobs = models.JSONField(
        blank=True,
        default=list
    )
    # Ai review
    ai_review = models.TextField(
    blank=True,
    null=True
)

    def __str__(self):
        return f"{self.user.username} - Resume"

    class Meta:
        ordering = ['-uploaded_at']

