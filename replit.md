# Overview

This is an interactive quiz application built with Streamlit that presents users with multiple-choice trivia questions. The application features a comprehensive question bank covering Geography, Science, History, and General Knowledge with three difficulty levels. Users can test their knowledge, compete on a leaderboard, and even create their own custom questions.

# User Preferences

Preferred communication style: Simple, everyday language.

# Recent Changes (December 2025)

- Added quiz categories (Geography, Science, History, General Knowledge) and difficulty levels (Easy, Medium, Hard)
- Implemented question randomization to shuffle questions each quiz attempt
- Added timer functionality with configurable time limits (10-120 seconds per question)
- Created PostgreSQL database for persistent leaderboard with high scores
- Built custom quiz creation interface for adding/managing questions in the question bank

# System Architecture

## Frontend Architecture

**Framework**: Streamlit
- **Rationale**: Streamlit provides a rapid development framework for creating interactive web applications using pure Python, eliminating the need for separate HTML/CSS/JavaScript development
- **Approach**: Multi-page application pattern with sidebar navigation between Home, Quiz, Leaderboard, and Manage Questions pages
- **Pros**: Fast prototyping, easy state management, built-in interactivity
- **Cons**: Limited customization compared to traditional web frameworks, requires Python runtime

## Application Structure

**Single-Module Design** (app.py)
- **Pages**: Home, Quiz, Results, Leaderboard, Manage Questions
- **State Management**: Streamlit session state for tracking quiz progress, answers, timer, and page navigation
- **Data Sources**: Built-in questions (hardcoded) + Custom questions (PostgreSQL database)

## Data Model

**Question Structure**:
```python
{
    "question": str,
    "options": list[str],  # 4 options
    "correct": str,
    "category": str,  # Geography, Science, History, General Knowledge
    "difficulty": str,  # Easy, Medium, Hard
    "custom": bool  # True if user-created
}
```

**Database Tables**:
- `leaderboard`: player_name, score, total_questions, percentage, category, difficulty, time_taken, created_at
- `custom_questions`: question, option_a-d, correct_answer, category, difficulty, created_at

## Key Features

1. **Category & Difficulty Selection**: Filter questions by topic and difficulty level
2. **Question Randomization**: Questions shuffled each quiz attempt, capped at 10 questions
3. **Timer**: Optional per-question timer with configurable duration (10-120 seconds)
4. **Leaderboard**: Persistent high scores sorted by percentage and completion time
5. **Custom Questions**: Create, view, and delete user-created questions stored in database

# External Dependencies

## Required Libraries

- **Streamlit**: Core web application framework for building the user interface
- **psycopg2-binary**: PostgreSQL database adapter for Python
- **random**: Python standard library module for question shuffling
- **time**: Python standard library module for timer functionality

## Database

- **PostgreSQL**: Persistent storage for leaderboard scores and custom questions
- Environment variable: DATABASE_URL

## Environment Variables

- `DATABASE_URL`: PostgreSQL connection string (automatically configured)
