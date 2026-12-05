# SkillForge AI – Personalized AI Learning Platform

SkillForge AI is an AI-powered personalized learning platform developed using Django, Python, and MySQL. It helps learners follow structured learning paths based on their career goals, track their progress, complete assessments, and receive personalized learning recommendations.

This project is developed as a prototype to demonstrate the integration of web development, database management, and Generative AI.

## Features

- **User Authentication:** User registration, login, and logout.
- **Profile Setup:** Select career goals, current skill level, weekly learning goals, and learning preferences.
- **Personalized Learning Paths:** Structured learning paths based on user profiles.
- **Lesson Management:** Access learning modules and individual lessons.
- **Assessment System:** Complete quizzes and evaluate learning performance.
- **Progress Tracking:** Monitor completed lessons, assessment scores, and learning progress.
- **AI-Powered Recommendations:** Generate personalized learning guidance using Google's Gemini API.
- **Fallback Recommendations:** Provide rule-based recommendations when AI generation is unavailable or incomplete.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, Django |
| Frontend | HTML, CSS |
| Database | MySQL |
| AI Integration | Google Gemini API |
| Development Environment | PyCharm |

## Application Workflow

1. Register or log in.
2. Set up your learning profile.
3. Select a target career role and learning preferences.
4. Access your personalized learning path.
5. Study lessons and complete assessments.
6. Track learning progress.
7. Receive personalized learning recommendations.

## Project Structure

```text
SkillForgeAI/
│
├── core/
│   ├── migrations/
│   ├── templates/
│   ├── static/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── ai_service.py
│
├── static/
│   └── css/
│
├── manage.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

*The structure above is illustrative; update it to match the actual repository.*

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd SkillForgeAI
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file using `.env.example` as a reference.

Add your own MySQL database credentials and Gemini API key.

**Never commit your `.env` file or API key to GitHub.**

### 5. Configure the database

Create a MySQL database and configure its connection details in your environment variables and Django settings.

Run migrations:

```bash
python manage.py migrate
```

### 6. Start the development server

```bash
python manage.py runserver
```

Open:

```text
http://127.0.0.1:8000/
```

## Project Status

**Status: Prototype**

SkillForge AI demonstrates personalized learning workflows, assessment-based progress tracking, and Generative AI integration. Further improvements and enhancements may be added in future versions.

## Future Enhancements

- More comprehensive learning content.
- Improved AI-based skill-gap analysis.
- Additional assessment types.
- Enhanced analytics and progress visualizations.
- Deployment and production improvements.

## Author

Developed as a personal project to explore Django web development, database integration, and Generative AI.