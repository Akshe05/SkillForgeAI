from django.contrib import admin

from .models import (
    UserProfile,
    LearningPath,
    Module,
    Lesson,
    UserProgress,
    Assessment,
    AssessmentQuestion,
    AIRecommendation,
)


admin.site.register(UserProfile)
admin.site.register(LearningPath)
admin.site.register(Module)
admin.site.register(Lesson)
admin.site.register(UserProgress)
admin.site.register(Assessment)
admin.site.register(AssessmentQuestion)
admin.site.register(AIRecommendation)