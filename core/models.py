from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class UserProfile(models.Model):

    LEVEL_CHOICES = [
        ('Foundation', 'Foundation'),
        ('Project Builder', 'Project Builder'),
        ('Job Ready', 'Job Ready'),
    ]
    LEARNING_MODE_CHOICES = [
        ('flexible', 'Flexible Learning'),
        ('ai', 'AI Recommended Path'),
    ]
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )


    target_role = models.CharField(
        max_length=100,
        blank=True
    )


    current_level = models.CharField(
        max_length=20,
        choices=LEVEL_CHOICES,
        default='Foundation'
    )


    current_skills = models.TextField(
        blank=True
    )


    education_level = models.CharField(
        max_length=100,
        blank=True
    )


    daily_hours = models.IntegerField(
        default=1
    )


    learning_goal = models.TextField(
        blank=True
    )


    streak_days = models.IntegerField(
        default=0
    )


    weekly_goal = models.IntegerField(
        default=10
    )
    learning_mode = models.CharField(
        max_length=20,
        choices=LEARNING_MODE_CHOICES,
        default='ai'
    )

    def __str__(self):
        return self.user.username

class LearningPath(models.Model):

    target_role = models.CharField(
        max_length=100,
        null=True,
        blank=True
    )

    level = models.CharField(
        max_length=20,
        choices=UserProfile.LEVEL_CHOICES,
        null=True,
        blank=True
    )

    title = models.CharField(
        max_length=200
    )

    description = models.TextField(
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return self.title

class Module(models.Model):

    learning_path = models.ForeignKey(
        LearningPath,
        on_delete=models.CASCADE,
        related_name="modules"
    )

    title = models.CharField(
        max_length=200
    )

    description = models.TextField(
        blank=True
    )

    order = models.PositiveIntegerField()

    def __str__(self):
        return self.title

class Lesson(models.Model):

    module = models.ForeignKey(
        Module,
        on_delete=models.CASCADE,
        related_name="lessons"
    )

    title = models.CharField(
        max_length=200
    )

    content = models.TextField()

    video_url = models.URLField(
        blank=True, null=True
    )

    order = models.PositiveIntegerField()

    estimated_minutes = models.PositiveIntegerField(
        default=30
    )

    def __str__(self):
        return self.title

class UserProgress(models.Model):

    STATUS_CHOICES = [
        ('locked', 'Locked'),
        ('learning', 'Learning'),
        ('completed', 'Completed'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="progress"
    )

    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name="user_progress"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='locked'
    )

    score = models.PositiveIntegerField(
        default=0
    )

    attempts = models.PositiveIntegerField(
        default=0
    )

    started_at = models.DateTimeField(
        null=True,
        blank=True
    )

    completed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'lesson'],
                name='unique_user_lesson_progress'
            )
        ]

    def __str__(self):
        return f"{self.user.username} - {self.lesson.title}"

class Assessment(models.Model):

    lesson = models.OneToOneField(
        Lesson,
        on_delete=models.CASCADE,
        related_name="assessment"
    )

    title = models.CharField(
        max_length=200
    )

    passing_score = models.PositiveIntegerField(
        default=80
    )

    def __str__(self):
        return self.title

class AssessmentQuestion(models.Model):

    assessment = models.ForeignKey(
        Assessment,
        on_delete=models.CASCADE,
        related_name="questions"
    )

    question = models.TextField()

    option_a = models.CharField(
        max_length=255
    )

    option_b = models.CharField(
        max_length=255
    )

    option_c = models.CharField(
        max_length=255
    )

    option_d = models.CharField(
        max_length=255
    )

    correct_answer = models.CharField(
        max_length=1
    )

    def __str__(self):
        return self.question

class AIRecommendation(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="ai_recommendations"
    )

    recommendation_type = models.CharField(
        max_length=50
    )

    message = models.TextField()

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    is_read = models.BooleanField(
        default=False
    )

    def __str__(self):
        return f"{self.user.username} - {self.recommendation_type}"


class LearningSession(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="learning_sessions"
    )

    lesson = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name="learning_sessions"
    )

    started_at = models.DateTimeField()

    ended_at = models.DateTimeField(
        null=True,
        blank=True
    )

    def __str__(self):
        return f"{self.user.username} - {self.lesson.title}"