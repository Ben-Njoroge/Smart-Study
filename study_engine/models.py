from django.db import models

class StudySession(models.Model):
    unit_name = models.CharField(max_length=200)
    processed_summary = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.unit_name

class StudyFile(models.Model):
    """Stores the individual files before they are merged for Gemini"""
    session = models.ForeignKey(StudySession, related_name='files', on_delete=models.CASCADE)
    
    CATEGORY_CHOICES = [
        ('OUTLINE', 'Course Outline / Past Paper'),
        ('LECTURE', 'Lecture Note / Lesson Content'),
    ]
    file_category = models.CharField(max_length=10, choices=CATEGORY_CHOICES)
    file = models.FileField(upload_to='study_materials/')

    def __str__(self):
        return f"{self.file_category} - {self.session.unit_name}"