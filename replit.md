# Overview

This is a simple quiz application built with Streamlit that presents users with multiple-choice trivia questions. The application contains a question bank covering various topics including geography, science, history, and general knowledge. Users can test their knowledge by selecting answers from provided options.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture

**Framework**: Streamlit
- **Rationale**: Streamlit provides a rapid development framework for creating interactive web applications using pure Python, eliminating the need for separate HTML/CSS/JavaScript development
- **Approach**: Single-page application (SPA) pattern where the entire quiz interface is rendered through Streamlit's declarative UI components
- **Pros**: Fast prototyping, easy state management, built-in interactivity
- **Cons**: Limited customization compared to traditional web frameworks, requires Python runtime

## Application Structure

**Single-Module Design** (app.py)
- **Rationale**: The application is simple enough to be contained in a single file without complex routing or multiple views
- **Data Storage**: In-memory data structure (Python list of dictionaries) for storing quiz questions
- **State Management**: Relies on Streamlit's session state for tracking user progress and answers
- **Pros**: Simple to understand and maintain, no file navigation required
- **Cons**: Not scalable for larger applications, harder to test individual components

## Data Model

**Question Structure**:
```python
{
    "question": str,
    "options": list[str],
    "correct": str
}
```
- **Rationale**: Simple dictionary structure that's easy to iterate over and extend
- **Alternative Considered**: Database storage was likely not needed due to static question set
- **Pros**: No external dependencies, fast access, easy to modify
- **Cons**: Questions are hardcoded, no persistence layer for user scores

# External Dependencies

## Required Libraries

- **Streamlit**: Core web application framework for building the user interface
- **random**: Python standard library module (likely used for question shuffling or randomization)

## Notable Absence

- No database system (questions are stored in-memory)
- No authentication/authorization system
- No external APIs or third-party service integrations
- No persistent storage for user progress or scores