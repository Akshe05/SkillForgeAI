from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib import messages
from .models import UserProfile, LearningPath, UserProgress, Module, Lesson, Assessment, AIRecommendation, \
    LearningSession
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db.models import Prefetch
from django.db.models import F, ExpressionWrapper, DurationField, Sum, Avg
from datetime import timedelta
from .ai_service import generate_ai_response

# Create your views here.
def home(request):
    return render(request,"home.html")

def register(request):

    if request.method == "POST":

        fullname = request.POST["fullname"]
        username = request.POST["username"]
        email = request.POST["email"]
        password = request.POST["password"]
        confirm_password = request.POST["confirm_password"]

        # Check if passwords match
        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect("register")

        # Check username
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect("register")

        # Check email
        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered.")
            return redirect("register")

        # Create User
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=fullname
        )

        # Create UserProfile
        UserProfile.objects.create(user=user)

        messages.success(request, "Registration Successful!")

        return redirect("login")

    return render(request, "register.html")

def user_login(request):
    if request.method=="POST":
        username=request.POST["username"]
        password=request.POST["password"]

        user=authenticate(request,username=username,password=password)
        if user is not None:
            login(request, user)
            profile = UserProfile.objects.get(user=user)

            if not profile.target_role\
                    :
                return redirect("profile_setup")

            return redirect("dashboard")

        else:
            messages.error(request, "Invalid Username or Password")

    return render(request, "login.html")

def user_logout(request):
    logout(request)
    return redirect("login")

@login_required
def dashboard(request):

    profile = UserProfile.objects.get(
        user=request.user
    )

    learning_path = LearningPath.objects.filter(
        target_role=profile.target_role,
        level=profile.current_level
    ).first()

    # --------------------------------
    # Learning Path Progress
    # --------------------------------

    total_lessons = 0
    completed_lessons = 0
    progress_percentage = 0
    learning_path_completed = False
    current_lesson = None

    if learning_path:

        total_lessons = Lesson.objects.filter(
            module__learning_path=learning_path
        ).count()

        completed_lessons = UserProgress.objects.filter(
            user=request.user,
            lesson__module__learning_path=learning_path,
            status="completed"
        ).count()

        if total_lessons > 0:

            progress_percentage = round(
                (completed_lessons / total_lessons) * 100
            )

        if (
            total_lessons > 0
            and completed_lessons == total_lessons
        ):

            learning_path_completed = True

        current_progress = UserProgress.objects.filter(
            user=request.user,
            lesson__module__learning_path=learning_path,
            status="learning"
        ).select_related(
            "lesson"
        ).order_by(
            "lesson__module__order",
            "lesson__order"
        ).first()

        if current_progress:

            current_lesson = current_progress.lesson

    # --------------------------------
    # Latest AI Recommendation
    # --------------------------------

    latest_recommendation = AIRecommendation.objects.filter(
        user=request.user
    ).order_by(
        "-created_at"
    ).first()

    # --------------------------------
    # Weekly Learning Time
    # --------------------------------

    now = timezone.now()

    # Monday of the current week
    week_start = now - timedelta(
        days=now.weekday()
    )

    weekly_learning_time = LearningSession.objects.filter(
        user=request.user,
        started_at__gte=week_start,
        ended_at__isnull=False
    ).annotate(
        duration=ExpressionWrapper(
            F("ended_at") - F("started_at"),
            output_field=DurationField()
        )
    ).aggregate(
        total_time=Sum("duration")
    )["total_time"]

    # No completed sessions this week
    if weekly_learning_time is None:

        weekly_learning_time = timedelta()

    # Convert duration to minutes
    weekly_minutes = int(
        weekly_learning_time.total_seconds() / 60
    )

    # Weekly goal is stored in hours
    weekly_goal_minutes = profile.weekly_goal * 60

    # Calculate weekly goal percentage
    weekly_goal_percentage = 0

    if weekly_goal_minutes > 0:

        weekly_goal_percentage = round(
            (weekly_minutes / weekly_goal_minutes) * 100
        )
    weekly_hours = weekly_minutes // 60
    weekly_remaining_minutes = weekly_minutes % 60

    # Do not display more than 100%
    weekly_goal_percentage = min(
        weekly_goal_percentage,
        100
    )

    streak_days = calculate_learning_streak(
        request.user
    )

    # --------------------------------
    # Overall Learning Analytics
    # --------------------------------

    total_learning_time = LearningSession.objects.filter(
        user=request.user,
        ended_at__isnull=False
    ).annotate(
        duration=ExpressionWrapper(
            F("ended_at") - F("started_at"),
            output_field=DurationField()
        )
    ).aggregate(
        total_time=Sum("duration")
    )["total_time"]

    if total_learning_time is None:
        total_learning_time = timedelta()

    total_learning_minutes = int(
        total_learning_time.total_seconds() / 60
    )

    total_learning_hours = total_learning_minutes // 60

    total_learning_remaining_minutes = (
            total_learning_minutes % 60
    )
    total_assessment_attempts = UserProgress.objects.filter(
        user=request.user
    ).aggregate(
        total_attempts=Sum("attempts")
    )["total_attempts"]

    if total_assessment_attempts is None:
        total_assessment_attempts = 0

    average_assessment_score = UserProgress.objects.filter(
        user=request.user,
        attempts__gt=0
    ).aggregate(
        average_score=Avg("score")
    )["average_score"]

    if average_assessment_score is None:

        average_assessment_score = 0
    else:

        average_assessment_score = round(
            average_assessment_score
        )
    skill_gaps = get_skill_gaps(
        request.user,
        learning_path
    )
    module_skill_gaps = get_module_skill_gaps(
        request.user,
        learning_path
    )

    return render(
        request,
        "dashboard.html",
        {
            "profile": profile,
            "learning_path": learning_path,

            "total_lessons": total_lessons,
            "completed_lessons": completed_lessons,
            "progress_percentage": progress_percentage,

            "current_lesson": current_lesson,
            "learning_path_completed": learning_path_completed,

            "latest_recommendation": latest_recommendation,

            "weekly_minutes": weekly_minutes,
            "weekly_goal_percentage": weekly_goal_percentage,
            "weekly_hours": weekly_hours,
            "weekly_remaining_minutes": weekly_remaining_minutes,
            "streak_days": streak_days,
            "total_learning_hours": total_learning_hours,
            "total_learning_remaining_minutes":
                total_learning_remaining_minutes,
            "total_assessment_attempts":
                total_assessment_attempts,

            "average_assessment_score":
                average_assessment_score,
            "skill_gaps":skill_gaps,
            "module_skill_gaps":module_skill_gaps
        }
    )
@login_required
def profile_setup(request):

    profile = UserProfile.objects.get(
        user=request.user
    )

    if request.method == "POST":

        profile.target_role = request.POST["target_role"]

        profile.current_level = request.POST["current_level"]

        profile.learning_mode = request.POST["learning_mode"]

        profile.weekly_goal = request.POST["weekly_goal"]

        profile.save()

        return redirect("dashboard")

    return render(
        request,
        "profile_setup.html",
        {
            "profile": profile
        }
    )

@login_required
def lesson_detail(request, lesson_id):
    lesson=get_object_or_404(Lesson,id=lesson_id)
    progress, created=UserProgress.objects.get_or_create(user=request.user, lesson=lesson)
    active_session = LearningSession.objects.filter(
        user=request.user,
        lesson=lesson,
        ended_at__isnull=True
    ).first()
    return render(request,"lesson_detail.html",
                  {
                      "lesson":lesson,
                      "progress":progress,
                      'active_session':active_session,
                  }
                )

@login_required
def learning_path(request):

    profile = UserProfile.objects.get(
        user=request.user
    )

    learning_path = LearningPath.objects.filter(
        target_role=profile.target_role,
        level=profile.current_level
    ).first()

    if not learning_path:
        return render(
            request,
            "learning_path.html",
            {
                "learning_path": None,
                "modules": [],
                "profile": profile
            }
        )

    initialize_user_progress(request.user)

    user_progress = UserProgress.objects.filter(
        user=request.user
    )

    modules = learning_path.modules.prefetch_related(
        Prefetch(
            "lessons__user_progress",
            queryset=user_progress
        )
    ).order_by("order")

    return render(
        request,
        "learning_path.html",
        {
            "learning_path": learning_path,
            "modules": modules,
            "profile": profile
        }
    )

def initialize_user_progress(user):

    profile = UserProfile.objects.get(
        user=user
    )

    learning_path = LearningPath.objects.filter(
        target_role=profile.target_role,
        level=profile.current_level
    ).first()

    if not learning_path:
        return


    lessons = Lesson.objects.filter(
        module__learning_path=learning_path
    )


    for lesson in lessons:

        UserProgress.objects.get_or_create(
            user=user,
            lesson=lesson,

            defaults={
                "status": "locked",
                "score": 0,
                "attempts": 0,
                "started_at": None,
                "completed_at": None,
            }
        )


@login_required
def start_lesson(request, lesson_id):

    if request.method != "POST":
        return redirect(
            "lesson_detail",
            lesson_id=lesson_id
        )

    lesson = get_object_or_404(
        Lesson,
        id=lesson_id
    )

    progress, created = UserProgress.objects.get_or_create(
        user=request.user,
        lesson=lesson
    )

    if progress.status == "completed":
        return redirect(
            "lesson_detail",
            lesson_id=lesson.id
        )

    progress.status = "learning"

    if progress.started_at is None:
        progress.started_at = timezone.now()

    progress.save()

    active_session = LearningSession.objects.filter(
        user=request.user,
        lesson=lesson,
        ended_at__isnull=True
    ).first()

    if not active_session:
        LearningSession.objects.create(
            user=request.user,
            lesson=lesson,
            started_at=timezone.now()
        )

    return redirect(
        "lesson_detail",
        lesson_id=lesson.id
    )

@login_required
def end_learning_session(request, lesson_id):

    if request.method != "POST":
        return redirect(
            "lesson_detail",
            lesson_id=lesson_id
        )

    lesson = get_object_or_404(
        Lesson,
        id=lesson_id
    )

    session = LearningSession.objects.filter(
        user=request.user,
        lesson=lesson,
        ended_at__isnull=True
    ).order_by("-started_at").first()

    if session:

        session.ended_at = timezone.now()
        session.save()

    return redirect(
        "home"
    )

@login_required
def take_assessment(request, lesson_id):

    lesson = get_object_or_404(
        Lesson,
        id=lesson_id
    )

    progress = get_object_or_404(
        UserProgress,
        user=request.user,
        lesson=lesson
    )

    assessment = get_object_or_404(
        Assessment,
        lesson=lesson
    )

    questions = assessment.questions.all()

    # SUBMIT ASSESSMENT
    if request.method == "POST":

        correct_answers = 0

        for question in questions:

            selected_answer = request.POST.get(
                f"question_{question.id}"
            )

            if selected_answer == question.correct_answer:
                correct_answers += 1

        total_questions = questions.count()

        if total_questions > 0:
            score = round(
                (correct_answers / total_questions) * 100
            )
        else:
            score = 0

        previous_score = progress.score

        progress.score = score
        progress.attempts += 1

        if score >= assessment.passing_score:

            progress.status = "completed"
            progress.completed_at = timezone.now()

        else:

            progress.status = "learning"

        progress.save()

        generate_recommendation(
            request.user,
            lesson,
            score,
            previous_score
        )
        latest_recommendation = AIRecommendation.objects.filter(
            user=request.user
        ).order_by("-created_at").first()

        next_lesson=None

        if score >= assessment.passing_score:
            next_lesson=unlock_next_lesson(
                request.user,
                lesson
            )

        return render(
            request,
            "assessment_result.html",
            {
                "lesson": lesson,
                "assessment": assessment,
                "progress": progress,
                "score": score,
                "correct_answers": correct_answers,
                "total_questions": total_questions,
                "next_lesson": next_lesson,
                "latest_recommendation": latest_recommendation,
            }
        )

    return render(
        request,
        "assessment.html",
        {
            "lesson": lesson,
            "assessment": assessment,
            "questions": questions,
            "progress": progress,
        }
    )

def unlock_next_lesson(user,current_lesson):
    profile=UserProfile.objects.get(user=user)
    if profile.learning_mode=="flexible":
        return None
    current_module=current_lesson.module
    next_lesson=Lesson.objects.filter(module=current_module,
                                      order__gt=current_lesson.order).order_by("order").first()
    if not next_lesson:

        next_module = Module.objects.filter(
            learning_path=current_module.learning_path,
            order__gt=current_module.order
        ).order_by("order").first()

        if next_module:
            next_lesson = Lesson.objects.filter(
                module=next_module
            ).order_by("order").first()

    if next_lesson:
        UserProgress.objects.get_or_create(
            user=user, lesson=next_lesson,defaults={"status":"learning"}
        )

        progress=UserProgress.objects.get(user=user,lesson=next_lesson)
        if progress.status=="locked":
            progress.status="learning"
            progress.save()
        return next_lesson
    return None


def generate_recommendation(
    user,
    lesson,
    score,
    previous_score
):
    progress = UserProgress.objects.get(
        user=user,
        lesson=lesson
    )

    attempts = progress.attempts

    # --------------------------------
    # Previous performance in other lessons
    # --------------------------------

    previous_progress = UserProgress.objects.filter(
        user=user,
        attempts__gt=0
    ).exclude(
        lesson=lesson
    )

    previous_average = previous_progress.aggregate(
        average_score=Avg("score")
    )["average_score"]

    if previous_average is None:
        previous_average = 0
    else:
        previous_average = round(previous_average)

    significantly_below_average = (
        previous_average > 0
        and score < previous_average - 20
    )

    improved = (
        attempts > 1
        and score > previous_score
    )

    # --------------------------------
    # Module-level skill gap analysis
    # --------------------------------

    profile = UserProfile.objects.get(user=user)

    learning_path = LearningPath.objects.filter(
        target_role=profile.target_role,
        level=profile.current_level
    ).first()

    module_skill_gaps = get_module_skill_gaps(
        user,
        learning_path
    )

    current_module_gap = next(
        (
            gap for gap in module_skill_gaps
            if gap["module"].id == lesson.module_id
        ),
        None
    )

    module_average = None
    module_level = None

    if current_module_gap:
        module_average = current_module_gap["average_score"]
        module_level = current_module_gap["level"]

    # --------------------------------
    # Score below 50
    # --------------------------------

    if score < 50:

        recommendation_type = "revision"

        if module_level == "weak":

            message = (
                f"You scored {score}% in {lesson.title}. "
                f"Your {lesson.module.title} module average is "
                f"{module_average}%, indicating that this area "
                "needs additional attention. Revise the module "
                "fundamentals and practise the difficult topics "
                "before retrying."
            )

        elif attempts >= 3:

            message = (
                f"You scored {score}% in {lesson.title} "
                f"after {attempts} attempts. Review the lesson "
                "carefully and practise the fundamental concepts "
                "before trying again."
            )

        else:

            message = (
                f"You scored {score}% in {lesson.title}. "
                "Review the lesson and practise the basic concepts "
                "before attempting the assessment again."
            )

    # --------------------------------
    # Score from 50 to 79
    # --------------------------------

    elif score < 80:

        recommendation_type = "practice"

        if module_level == "weak":

            message = (
                f"You scored {score}% in {lesson.title}, and your "
                f"{lesson.module.title} module average is "
                f"{module_average}%. Strengthen your understanding "
                "of this module by revisiting its weaker lessons "
                "and practising related questions."
            )

        elif improved:

            message = (
                f"Your score improved to {score}% in {lesson.title}. "
                "Review the questions you missed and keep practising "
                "to reach the passing score."
            )

        elif significantly_below_average:

            message = (
                f"You scored {score}% in {lesson.title}, below your "
                f"previous average of {previous_average}%. Spend "
                "additional time practising this topic."
            )

        elif attempts >= 3:

            message = (
                f"You scored {score}% in {lesson.title} after "
                f"{attempts} attempts. Review the examples and "
                "practise related problems before retrying."
            )

        else:

            message = (
                f"You scored {score}% in {lesson.title}. "
                "You are making progress, but some concepts need "
                "more practice before you try again."
            )

    # --------------------------------
    # Score of 80 or above
    # --------------------------------

    else:

        recommendation_type = "progress"

        if module_level == "weak":

            message = (
                f"Well done! You scored {score}% in {lesson.title}. "
                f"Although you passed, your {lesson.module.title} "
                f"module average is {module_average}%. Continue to "
                "the next lesson while revisiting weaker topics "
                "in this module when needed."
            )

        elif improved:

            message = (
                f"Great improvement! You scored {score}% in "
                f"{lesson.title}. Your performance has improved. "
                "Continue to the next lesson."
            )

        else:

            message = (
                f"Great job! You scored {score}% in {lesson.title}. "
                "You have demonstrated good understanding. "
                "Continue to the next lesson."
            )

        # Preserve the existing rule-based recommendation
    rule_based_message = message

        # Build a personalized prompt for Gemini
    prompt = f"""
    You are SkillForge AI, a supportive educational assistant.

    Generate a personalized learning recommendation using
    the following information.

    Lesson: {lesson.title}
    Module: {lesson.module.title}
    Assessment score: {score}%
    Number of attempts: {attempts}
    Previous score for this lesson: {previous_score}%
    Average score in other attempted lessons: {previous_average}%
    Module average score: {module_average}
    Module skill level: {module_level}
    Recommendation category: {recommendation_type}

    Existing recommendation based on application rules:
    {rule_based_message}

    Instructions:
    - Write 3 to 5 clear, encouraging sentences.
    - Give practical advice relevant to this lesson.
    - Use simple English suitable for a student.
    - Refer to the supplied scores accurately.
    - Do not invent assessment results or skill gaps.
    - Do not change the recommendation category.
    - Do not promise that the student has mastered a topic
      unless the supplied information supports that conclusion.
    - Focus on useful next steps for learning.
    """

        # Try Gemini; retain the original message if it fails
    try:
        ai_message = generate_ai_response(prompt)

        if ai_message and ai_message.strip():
            message = ai_message.strip()
        else:
            message = rule_based_message

    except Exception as e:
        print("Gemini recommendation error:", e)
        message = rule_based_message

        # Save one recommendation to MySQL
    AIRecommendation.objects.create(
            user=user,
            recommendation_type=recommendation_type,
            message=message
    )
    return message


def calculate_learning_streak(user):

    sessions = LearningSession.objects.filter(
        user=user,
        ended_at__isnull=False
    ).order_by(
        "-started_at"
    )

    if not sessions.exists():
        return 0

    learning_dates = set()

    for session in sessions:

        learning_dates.add(
            timezone.localtime(
                session.started_at
            ).date()
        )

    today = timezone.localdate()

    if today not in learning_dates:
        return 0

    streak = 0
    current_date = today

    while current_date in learning_dates:

        streak += 1

        current_date -= timedelta(
            days=1
        )

    return streak

def get_skill_gaps(user, learning_path):

    if not learning_path:
        return []

    progress_records = UserProgress.objects.filter(
        user=user,
        lesson__module__learning_path=learning_path,
        attempts__gt=0
    ).select_related(
        "lesson",
        "lesson__module"
    ).order_by(
        "score"
    )

    skill_gaps = []

    for progress in progress_records:

        if progress.score < 50:

            skill_gaps.append({
                "lesson": progress.lesson,
                "module": progress.lesson.module,
                "score": progress.score,
                "level": "weak",
            })

        elif progress.score < 80:

            skill_gaps.append({
                "lesson": progress.lesson,
                "module": progress.lesson.module,
                "score": progress.score,
                "level": "practice",
            })

    return skill_gaps

def get_module_skill_gaps(user, learning_path):

    if not learning_path:
        return []

    modules = Module.objects.filter(
        learning_path=learning_path
    ).prefetch_related(
        Prefetch(
            "lessons__user_progress",
            queryset=UserProgress.objects.filter(
                user=user,
                attempts__gt=0
            )
        )
    ).order_by(
        "order"
    )

    module_gaps = []

    for module in modules:

        scores = []

        for lesson in module.lessons.all():

            progress_list = list(
                lesson.user_progress.all()
            )

            if progress_list:

                progress = progress_list[0]

                scores.append(
                    progress.score
                )

        if not scores:
            continue

        average_score = round(
            sum(scores) / len(scores)
        )

        if average_score < 50:

            level = "weak"

        elif average_score < 80:

            level = "practice"

        else:

            level = "strong"

        module_gaps.append({
            "module": module,
            "average_score": average_score,
            "level": level,
            "lessons_attempted": len(scores),
        })

    # Weakest modules first
    module_gaps.sort(
        key=lambda item: item["average_score"]
    )

    return module_gaps