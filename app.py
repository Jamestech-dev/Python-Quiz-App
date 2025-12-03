import streamlit as st
import random

QUIZ_QUESTIONS = [
    {
        "question": "What is the capital of France?",
        "options": ["London", "Berlin", "Paris", "Madrid"],
        "correct": "Paris"
    },
    {
        "question": "Which planet is known as the Red Planet?",
        "options": ["Venus", "Mars", "Jupiter", "Saturn"],
        "correct": "Mars"
    },
    {
        "question": "What is the largest ocean on Earth?",
        "options": ["Atlantic Ocean", "Indian Ocean", "Arctic Ocean", "Pacific Ocean"],
        "correct": "Pacific Ocean"
    },
    {
        "question": "Who painted the Mona Lisa?",
        "options": ["Vincent van Gogh", "Pablo Picasso", "Leonardo da Vinci", "Michelangelo"],
        "correct": "Leonardo da Vinci"
    },
    {
        "question": "What is the chemical symbol for gold?",
        "options": ["Go", "Gd", "Au", "Ag"],
        "correct": "Au"
    },
    {
        "question": "Which country is home to the kangaroo?",
        "options": ["New Zealand", "South Africa", "Australia", "India"],
        "correct": "Australia"
    },
    {
        "question": "What is the largest mammal in the world?",
        "options": ["Elephant", "Blue Whale", "Giraffe", "Hippopotamus"],
        "correct": "Blue Whale"
    },
    {
        "question": "In which year did World War II end?",
        "options": ["1943", "1944", "1945", "1946"],
        "correct": "1945"
    },
    {
        "question": "What is the smallest prime number?",
        "options": ["0", "1", "2", "3"],
        "correct": "2"
    },
    {
        "question": "Which element has the atomic number 1?",
        "options": ["Helium", "Hydrogen", "Oxygen", "Carbon"],
        "correct": "Hydrogen"
    }
]

def init_session_state():
    if "current_question" not in st.session_state:
        st.session_state.current_question = 0
    if "score" not in st.session_state:
        st.session_state.score = 0
    if "answers" not in st.session_state:
        st.session_state.answers = {}
    if "quiz_completed" not in st.session_state:
        st.session_state.quiz_completed = False
    if "show_feedback" not in st.session_state:
        st.session_state.show_feedback = False
    if "selected_answer" not in st.session_state:
        st.session_state.selected_answer = None

def reset_quiz():
    st.session_state.current_question = 0
    st.session_state.score = 0
    st.session_state.answers = {}
    st.session_state.quiz_completed = False
    st.session_state.show_feedback = False
    st.session_state.selected_answer = None
    for i in range(len(QUIZ_QUESTIONS)):
        key = f"q_{i}"
        if key in st.session_state:
            del st.session_state[key]

def display_progress():
    total_questions = len(QUIZ_QUESTIONS)
    current = st.session_state.current_question + 1
    progress = current / total_questions
    st.progress(progress)
    st.write(f"Question {current} of {total_questions}")

def display_question():
    question_data = QUIZ_QUESTIONS[st.session_state.current_question]
    
    st.subheader(question_data["question"])
    
    selected = st.radio(
        "Select your answer:",
        question_data["options"],
        key=f"q_{st.session_state.current_question}",
        index=None
    )
    
    return selected

def check_answer(selected, correct):
    is_correct = selected == correct
    if is_correct:
        st.success("Correct!")
        if st.session_state.current_question not in st.session_state.answers:
            st.session_state.score += 1
    else:
        st.error(f"Incorrect! The correct answer is: {correct}")
    
    st.session_state.answers[st.session_state.current_question] = {
        "selected": selected,
        "correct": correct,
        "is_correct": is_correct
    }
    st.session_state.show_feedback = True

def display_results():
    total_questions = len(QUIZ_QUESTIONS)
    score = st.session_state.score
    percentage = (score / total_questions) * 100
    
    st.title("Quiz Complete!")
    
    st.markdown("---")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Score", f"{score}/{total_questions}")
    with col2:
        st.metric("Percentage", f"{percentage:.0f}%")
    with col3:
        if percentage >= 80:
            st.metric("Grade", "Excellent!")
        elif percentage >= 60:
            st.metric("Grade", "Good!")
        elif percentage >= 40:
            st.metric("Grade", "Fair")
        else:
            st.metric("Grade", "Keep Practicing")
    
    st.markdown("---")
    
    if percentage >= 80:
        st.balloons()
        st.success("Outstanding performance! You really know your stuff!")
    elif percentage >= 60:
        st.info("Good job! You have a solid knowledge base.")
    elif percentage >= 40:
        st.warning("Not bad, but there's room for improvement.")
    else:
        st.error("Keep studying! Practice makes perfect.")
    
    st.markdown("---")
    st.subheader("Review Your Answers")
    
    for i, question_data in enumerate(QUIZ_QUESTIONS):
        answer_info = st.session_state.answers.get(i, {})
        with st.expander(f"Question {i + 1}: {question_data['question']}"):
            if answer_info:
                if answer_info["is_correct"]:
                    st.success(f"Your answer: {answer_info['selected']} - Correct!")
                else:
                    st.error(f"Your answer: {answer_info['selected']}")
                    st.info(f"Correct answer: {answer_info['correct']}")
            else:
                st.warning("Not answered")
    
    st.markdown("---")
    if st.button("Take Quiz Again", type="primary", use_container_width=True):
        reset_quiz()
        st.rerun()

def main():
    st.set_page_config(
        page_title="Quiz App",
        page_icon="🧠",
        layout="centered"
    )
    
    init_session_state()
    
    st.title("🧠 Quiz App")
    st.markdown("Test your knowledge with these fun questions!")
    
    st.markdown("---")
    
    if st.session_state.quiz_completed:
        display_results()
    else:
        display_progress()
        
        st.markdown("---")
        
        selected = display_question()
        
        st.markdown("---")
        
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col2:
            if not st.session_state.show_feedback:
                if st.button("Submit Answer", type="primary", use_container_width=True, disabled=selected is None):
                    if selected:
                        correct = QUIZ_QUESTIONS[st.session_state.current_question]["correct"]
                        check_answer(selected, correct)
                        st.rerun()
            else:
                is_last_question = st.session_state.current_question >= len(QUIZ_QUESTIONS) - 1
                button_text = "See Results" if is_last_question else "Next Question"
                
                if st.button(button_text, type="primary", use_container_width=True):
                    if is_last_question:
                        st.session_state.quiz_completed = True
                    else:
                        st.session_state.current_question += 1
                        st.session_state.show_feedback = False
                        st.session_state.selected_answer = None
                    st.rerun()
        
        if st.session_state.show_feedback:
            answer_info = st.session_state.answers.get(st.session_state.current_question, {})
            if answer_info:
                if answer_info["is_correct"]:
                    st.success("Correct!")
                else:
                    st.error(f"Incorrect! The correct answer is: {answer_info['correct']}")

if __name__ == "__main__":
    main()
