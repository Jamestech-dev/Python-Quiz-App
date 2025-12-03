import streamlit as st
import random
import time
import os
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime

CATEGORIES = ["All", "Geography", "Science", "History", "General Knowledge"]
DIFFICULTIES = ["All", "Easy", "Medium", "Hard"]

QUIZ_QUESTIONS = [
    {"question": "What is the capital of France?", "options": ["London", "Berlin", "Paris", "Madrid"], "correct": "Paris", "category": "Geography", "difficulty": "Easy"},
    {"question": "What is the capital of Japan?", "options": ["Seoul", "Beijing", "Tokyo", "Bangkok"], "correct": "Tokyo", "category": "Geography", "difficulty": "Easy"},
    {"question": "Which country has the largest population?", "options": ["USA", "India", "China", "Russia"], "correct": "China", "category": "Geography", "difficulty": "Medium"},
    {"question": "What is the longest river in the world?", "options": ["Amazon", "Nile", "Yangtze", "Mississippi"], "correct": "Nile", "category": "Geography", "difficulty": "Medium"},
    {"question": "Which country is known as the Land of the Rising Sun?", "options": ["China", "Japan", "Thailand", "Vietnam"], "correct": "Japan", "category": "Geography", "difficulty": "Easy"},
    {"question": "What is the smallest country in the world?", "options": ["Monaco", "San Marino", "Vatican City", "Liechtenstein"], "correct": "Vatican City", "category": "Geography", "difficulty": "Hard"},
    
    {"question": "Which planet is known as the Red Planet?", "options": ["Venus", "Mars", "Jupiter", "Saturn"], "correct": "Mars", "category": "Science", "difficulty": "Easy"},
    {"question": "What is the chemical symbol for gold?", "options": ["Go", "Gd", "Au", "Ag"], "correct": "Au", "category": "Science", "difficulty": "Medium"},
    {"question": "Which element has the atomic number 1?", "options": ["Helium", "Hydrogen", "Oxygen", "Carbon"], "correct": "Hydrogen", "category": "Science", "difficulty": "Easy"},
    {"question": "What is the largest mammal in the world?", "options": ["Elephant", "Blue Whale", "Giraffe", "Hippopotamus"], "correct": "Blue Whale", "category": "Science", "difficulty": "Easy"},
    {"question": "What is the smallest prime number?", "options": ["0", "1", "2", "3"], "correct": "2", "category": "Science", "difficulty": "Medium"},
    {"question": "What is the speed of light in km/s (approximately)?", "options": ["150,000", "300,000", "450,000", "600,000"], "correct": "300,000", "category": "Science", "difficulty": "Hard"},
    {"question": "What is the hardest natural substance on Earth?", "options": ["Gold", "Iron", "Diamond", "Platinum"], "correct": "Diamond", "category": "Science", "difficulty": "Easy"},
    {"question": "What gas do plants absorb from the atmosphere?", "options": ["Oxygen", "Nitrogen", "Carbon Dioxide", "Hydrogen"], "correct": "Carbon Dioxide", "category": "Science", "difficulty": "Easy"},
    
    {"question": "In which year did World War II end?", "options": ["1943", "1944", "1945", "1946"], "correct": "1945", "category": "History", "difficulty": "Easy"},
    {"question": "Who painted the Mona Lisa?", "options": ["Vincent van Gogh", "Pablo Picasso", "Leonardo da Vinci", "Michelangelo"], "correct": "Leonardo da Vinci", "category": "History", "difficulty": "Easy"},
    {"question": "Which ancient wonder was located in Alexandria?", "options": ["Hanging Gardens", "Lighthouse", "Colossus", "Mausoleum"], "correct": "Lighthouse", "category": "History", "difficulty": "Hard"},
    {"question": "Who was the first President of the United States?", "options": ["Thomas Jefferson", "John Adams", "George Washington", "Benjamin Franklin"], "correct": "George Washington", "category": "History", "difficulty": "Easy"},
    {"question": "In which year did the Titanic sink?", "options": ["1905", "1912", "1920", "1915"], "correct": "1912", "category": "History", "difficulty": "Medium"},
    {"question": "Who discovered America in 1492?", "options": ["Vasco da Gama", "Ferdinand Magellan", "Christopher Columbus", "Amerigo Vespucci"], "correct": "Christopher Columbus", "category": "History", "difficulty": "Easy"},
    
    {"question": "Which country is home to the kangaroo?", "options": ["New Zealand", "South Africa", "Australia", "India"], "correct": "Australia", "category": "General Knowledge", "difficulty": "Easy"},
    {"question": "What is the largest ocean on Earth?", "options": ["Atlantic Ocean", "Indian Ocean", "Arctic Ocean", "Pacific Ocean"], "correct": "Pacific Ocean", "category": "General Knowledge", "difficulty": "Easy"},
    {"question": "How many colors are in a rainbow?", "options": ["5", "6", "7", "8"], "correct": "7", "category": "General Knowledge", "difficulty": "Easy"},
    {"question": "What is the currency of Japan?", "options": ["Yuan", "Won", "Yen", "Ringgit"], "correct": "Yen", "category": "General Knowledge", "difficulty": "Medium"},
    {"question": "Which sport is known as the 'king of sports'?", "options": ["Basketball", "Football/Soccer", "Tennis", "Cricket"], "correct": "Football/Soccer", "category": "General Knowledge", "difficulty": "Medium"},
    {"question": "How many sides does a hexagon have?", "options": ["5", "6", "7", "8"], "correct": "6", "category": "General Knowledge", "difficulty": "Easy"},
]

def get_db_connection():
    try:
        conn = psycopg2.connect(os.environ.get("DATABASE_URL"))
        return conn
    except Exception as e:
        st.error(f"Database connection failed: {e}")
        return None

def init_database():
    conn = get_db_connection()
    if conn:
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS leaderboard (
                        id SERIAL PRIMARY KEY,
                        player_name VARCHAR(100) NOT NULL,
                        score INTEGER NOT NULL,
                        total_questions INTEGER NOT NULL,
                        percentage FLOAT NOT NULL,
                        category VARCHAR(50) NOT NULL,
                        difficulty VARCHAR(20) NOT NULL,
                        time_taken INTEGER,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS custom_questions (
                        id SERIAL PRIMARY KEY,
                        question TEXT NOT NULL,
                        option_a VARCHAR(255) NOT NULL,
                        option_b VARCHAR(255) NOT NULL,
                        option_c VARCHAR(255) NOT NULL,
                        option_d VARCHAR(255) NOT NULL,
                        correct_answer VARCHAR(255) NOT NULL,
                        category VARCHAR(50) NOT NULL,
                        difficulty VARCHAR(20) NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                conn.commit()
        except Exception as e:
            st.error(f"Database initialization failed: {e}")
        finally:
            conn.close()

def save_score(player_name, score, total_questions, percentage, category, difficulty, time_taken):
    conn = get_db_connection()
    if conn:
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO leaderboard (player_name, score, total_questions, percentage, category, difficulty, time_taken)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, (player_name, score, total_questions, percentage, category, difficulty, time_taken))
                conn.commit()
                return True
        except Exception as e:
            st.error(f"Failed to save score: {e}")
            return False
        finally:
            conn.close()
    return False

def get_leaderboard(limit=10):
    conn = get_db_connection()
    if conn:
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("""
                    SELECT player_name, score, total_questions, percentage, category, difficulty, time_taken, created_at
                    FROM leaderboard
                    ORDER BY percentage DESC, time_taken ASC
                    LIMIT %s
                """, (limit,))
                return cur.fetchall()
        except Exception as e:
            st.error(f"Failed to fetch leaderboard: {e}")
            return []
        finally:
            conn.close()
    return []

def save_custom_question(question, options, correct, category, difficulty):
    conn = get_db_connection()
    if conn:
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO custom_questions (question, option_a, option_b, option_c, option_d, correct_answer, category, difficulty)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, (question, options[0], options[1], options[2], options[3], correct, category, difficulty))
                conn.commit()
                return True
        except Exception as e:
            st.error(f"Failed to save question: {e}")
            return False
        finally:
            conn.close()
    return False

def get_custom_questions():
    conn = get_db_connection()
    if conn:
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("SELECT * FROM custom_questions ORDER BY created_at DESC")
                rows = cur.fetchall()
                questions = []
                for row in rows:
                    questions.append({
                        "id": row["id"],
                        "question": row["question"],
                        "options": [row["option_a"], row["option_b"], row["option_c"], row["option_d"]],
                        "correct": row["correct_answer"],
                        "category": row["category"],
                        "difficulty": row["difficulty"],
                        "custom": True
                    })
                return questions
        except Exception as e:
            return []
        finally:
            conn.close()
    return []

def delete_custom_question(question_id):
    conn = get_db_connection()
    if conn:
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM custom_questions WHERE id = %s", (question_id,))
                conn.commit()
                return True
        except Exception as e:
            st.error(f"Failed to delete question: {e}")
            return False
        finally:
            conn.close()
    return False

def filter_questions(category, difficulty):
    all_questions = QUIZ_QUESTIONS.copy()
    custom_qs = get_custom_questions()
    all_questions.extend(custom_qs)
    
    filtered = all_questions
    
    if category != "All":
        filtered = [q for q in filtered if q.get("category") == category]
    
    if difficulty != "All":
        filtered = [q for q in filtered if q.get("difficulty") == difficulty]
    
    return filtered

def init_session_state():
    if "page" not in st.session_state:
        st.session_state.page = "home"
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
    if "selected_category" not in st.session_state:
        st.session_state.selected_category = "All"
    if "selected_difficulty" not in st.session_state:
        st.session_state.selected_difficulty = "All"
    if "quiz_questions" not in st.session_state:
        st.session_state.quiz_questions = []
    if "timer_enabled" not in st.session_state:
        st.session_state.timer_enabled = False
    if "time_limit" not in st.session_state:
        st.session_state.time_limit = 30
    if "quiz_start_time" not in st.session_state:
        st.session_state.quiz_start_time = None
    if "question_start_time" not in st.session_state:
        st.session_state.question_start_time = None
    if "time_expired" not in st.session_state:
        st.session_state.time_expired = False
    if "total_time_taken" not in st.session_state:
        st.session_state.total_time_taken = 0
    if "score_saved" not in st.session_state:
        st.session_state.score_saved = False

def reset_quiz():
    st.session_state.current_question = 0
    st.session_state.score = 0
    st.session_state.answers = {}
    st.session_state.quiz_completed = False
    st.session_state.show_feedback = False
    st.session_state.quiz_questions = []
    st.session_state.quiz_start_time = None
    st.session_state.question_start_time = None
    st.session_state.time_expired = False
    st.session_state.total_time_taken = 0
    st.session_state.score_saved = False
    for i in range(50):
        key = f"q_{i}"
        if key in st.session_state:
            del st.session_state[key]

def start_quiz():
    filtered = filter_questions(st.session_state.selected_category, st.session_state.selected_difficulty)
    if len(filtered) == 0:
        st.error("No questions available for the selected category and difficulty. Please choose different options.")
        return False
    
    random.shuffle(filtered)
    st.session_state.quiz_questions = filtered[:min(10, len(filtered))]
    st.session_state.quiz_start_time = time.time()
    st.session_state.question_start_time = time.time()
    st.session_state.page = "quiz"
    return True

def display_progress():
    total_questions = len(st.session_state.quiz_questions)
    current = st.session_state.current_question + 1
    progress = current / total_questions
    st.progress(progress)
    
    col1, col2 = st.columns(2)
    with col1:
        st.write(f"Question {current} of {total_questions}")
    with col2:
        cat = st.session_state.selected_category
        diff = st.session_state.selected_difficulty
        st.write(f"Category: {cat} | Difficulty: {diff}")

def display_timer():
    if st.session_state.timer_enabled and st.session_state.question_start_time:
        elapsed = time.time() - st.session_state.question_start_time
        remaining = max(0, st.session_state.time_limit - elapsed)
        
        if remaining <= 0 and not st.session_state.show_feedback:
            st.session_state.time_expired = True
            return 0
        
        if remaining <= 10:
            st.warning(f"⏱️ Time remaining: {int(remaining)} seconds")
        else:
            st.info(f"⏱️ Time remaining: {int(remaining)} seconds")
        
        return remaining
    return None

def display_question():
    question_data = st.session_state.quiz_questions[st.session_state.current_question]
    
    difficulty_colors = {"Easy": "🟢", "Medium": "🟡", "Hard": "🔴"}
    diff_indicator = difficulty_colors.get(question_data.get("difficulty", ""), "")
    
    st.subheader(f"{diff_indicator} {question_data['question']}")
    
    if question_data.get("custom"):
        st.caption("📝 Custom Question")
    
    selected = st.radio(
        "Select your answer:",
        question_data["options"],
        key=f"q_{st.session_state.current_question}",
        index=None
    )
    
    return selected

def check_answer(selected, correct, timed_out=False):
    if timed_out:
        is_correct = False
        selected = "Time expired - No answer"
    else:
        is_correct = selected == correct
        if is_correct and st.session_state.current_question not in st.session_state.answers:
            st.session_state.score += 1
    
    st.session_state.answers[st.session_state.current_question] = {
        "selected": selected,
        "correct": correct,
        "is_correct": is_correct,
        "timed_out": timed_out
    }
    st.session_state.show_feedback = True
    st.session_state.time_expired = False

def display_results():
    total_questions = len(st.session_state.quiz_questions)
    score = st.session_state.score
    percentage = (score / total_questions) * 100
    
    if st.session_state.quiz_start_time:
        st.session_state.total_time_taken = int(time.time() - st.session_state.quiz_start_time)
    
    st.title("Quiz Complete!")
    
    st.markdown("---")
    
    col1, col2, col3, col4 = st.columns(4)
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
    with col4:
        mins = st.session_state.total_time_taken // 60
        secs = st.session_state.total_time_taken % 60
        st.metric("Time", f"{mins}m {secs}s")
    
    st.markdown("---")
    
    if not st.session_state.score_saved:
        with st.form("save_score_form"):
            st.subheader("Save Your Score to Leaderboard")
            player_name = st.text_input("Enter your name:", max_chars=50)
            submitted = st.form_submit_button("Save Score", type="primary")
            
            if submitted and player_name:
                if save_score(
                    player_name, 
                    score, 
                    total_questions, 
                    percentage,
                    st.session_state.selected_category,
                    st.session_state.selected_difficulty,
                    st.session_state.total_time_taken
                ):
                    st.session_state.score_saved = True
                    st.success("Score saved successfully!")
                    st.rerun()
    else:
        st.success("Your score has been saved to the leaderboard!")
    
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
    
    for i, question_data in enumerate(st.session_state.quiz_questions):
        answer_info = st.session_state.answers.get(i, {})
        with st.expander(f"Question {i + 1}: {question_data['question']}"):
            if answer_info:
                if answer_info.get("timed_out"):
                    st.warning("⏱️ Time expired - No answer submitted")
                    st.info(f"Correct answer: {answer_info['correct']}")
                elif answer_info["is_correct"]:
                    st.success(f"Your answer: {answer_info['selected']} - Correct!")
                else:
                    st.error(f"Your answer: {answer_info['selected']}")
                    st.info(f"Correct answer: {answer_info['correct']}")
            else:
                st.warning("Not answered")
    
    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Take Quiz Again", type="primary", use_container_width=True):
            reset_quiz()
            st.session_state.page = "home"
            st.rerun()
    with col2:
        if st.button("View Leaderboard", use_container_width=True):
            st.session_state.page = "leaderboard"
            st.rerun()

def display_home():
    st.title("🧠 Quiz App")
    st.markdown("Test your knowledge with fun trivia questions!")
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    with col1:
        st.session_state.selected_category = st.selectbox(
            "Select Category:",
            CATEGORIES,
            index=CATEGORIES.index(st.session_state.selected_category)
        )
    with col2:
        st.session_state.selected_difficulty = st.selectbox(
            "Select Difficulty:",
            DIFFICULTIES,
            index=DIFFICULTIES.index(st.session_state.selected_difficulty)
        )
    
    st.markdown("---")
    
    st.subheader("Timer Settings")
    st.session_state.timer_enabled = st.checkbox("Enable Timer", value=st.session_state.timer_enabled)
    
    if st.session_state.timer_enabled:
        st.session_state.time_limit = st.slider(
            "Seconds per question:",
            min_value=10,
            max_value=120,
            value=st.session_state.time_limit,
            step=5
        )
    
    st.markdown("---")
    
    filtered = filter_questions(st.session_state.selected_category, st.session_state.selected_difficulty)
    st.info(f"📚 {len(filtered)} questions available for selected options")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("Start Quiz", type="primary", use_container_width=True):
            if start_quiz():
                st.rerun()

def display_leaderboard():
    st.title("🏆 Leaderboard")
    st.markdown("Top quiz performances!")
    
    st.markdown("---")
    
    leaderboard = get_leaderboard(10)
    
    if leaderboard:
        for i, entry in enumerate(leaderboard):
            medal = ""
            if i == 0:
                medal = "🥇"
            elif i == 1:
                medal = "🥈"
            elif i == 2:
                medal = "🥉"
            else:
                medal = f"#{i+1}"
            
            with st.container():
                col1, col2, col3, col4, col5 = st.columns([1, 2, 1, 2, 1])
                with col1:
                    st.write(f"**{medal}**")
                with col2:
                    st.write(f"**{entry['player_name']}**")
                with col3:
                    st.write(f"{entry['score']}/{entry['total_questions']}")
                with col4:
                    st.write(f"{entry['percentage']:.0f}% | {entry['category']} | {entry['difficulty']}")
                with col5:
                    if entry['time_taken']:
                        mins = entry['time_taken'] // 60
                        secs = entry['time_taken'] % 60
                        st.write(f"{mins}m {secs}s")
                st.markdown("---")
    else:
        st.info("No scores yet! Be the first to take a quiz and make it to the leaderboard.")
    
    if st.button("← Back to Home", type="primary"):
        st.session_state.page = "home"
        st.rerun()

def display_manage_questions():
    st.title("📝 Manage Questions")
    st.markdown("Create and manage custom quiz questions!")
    
    st.markdown("---")
    
    with st.expander("➕ Add New Question", expanded=True):
        with st.form("add_question_form"):
            question = st.text_area("Question:", placeholder="Enter your question here...")
            
            col1, col2 = st.columns(2)
            with col1:
                option_a = st.text_input("Option A:")
                option_b = st.text_input("Option B:")
            with col2:
                option_c = st.text_input("Option C:")
                option_d = st.text_input("Option D:")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                correct = st.selectbox("Correct Answer:", ["Option A", "Option B", "Option C", "Option D"])
            with col2:
                category = st.selectbox("Category:", CATEGORIES[1:])
            with col3:
                difficulty = st.selectbox("Difficulty:", DIFFICULTIES[1:])
            
            submitted = st.form_submit_button("Add Question", type="primary")
            
            if submitted:
                if question and option_a and option_b and option_c and option_d:
                    options = [option_a, option_b, option_c, option_d]
                    correct_map = {"Option A": option_a, "Option B": option_b, "Option C": option_c, "Option D": option_d}
                    correct_answer = correct_map[correct]
                    
                    if save_custom_question(question, options, correct_answer, category, difficulty):
                        st.success("Question added successfully!")
                        st.rerun()
                else:
                    st.error("Please fill in all fields.")
    
    st.markdown("---")
    st.subheader("Your Custom Questions")
    
    custom_questions = get_custom_questions()
    
    if custom_questions:
        for q in custom_questions:
            with st.expander(f"📌 {q['question'][:50]}..."):
                st.write(f"**Question:** {q['question']}")
                st.write(f"**Options:** {', '.join(q['options'])}")
                st.write(f"**Correct Answer:** {q['correct']}")
                st.write(f"**Category:** {q['category']} | **Difficulty:** {q['difficulty']}")
                
                if st.button(f"Delete", key=f"delete_{q['id']}"):
                    if delete_custom_question(q['id']):
                        st.success("Question deleted!")
                        st.rerun()
    else:
        st.info("No custom questions yet. Add your first question above!")
    
    st.markdown("---")
    if st.button("← Back to Home", type="primary"):
        st.session_state.page = "home"
        st.rerun()

def display_quiz():
    display_progress()
    
    remaining = display_timer()
    
    if st.session_state.time_expired:
        correct = st.session_state.quiz_questions[st.session_state.current_question]["correct"]
        check_answer(None, correct, timed_out=True)
        st.rerun()
    
    st.markdown("---")
    
    selected = display_question()
    
    st.markdown("---")
    
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col2:
        if not st.session_state.show_feedback:
            if st.button("Submit Answer", type="primary", use_container_width=True, disabled=selected is None):
                if selected:
                    correct = st.session_state.quiz_questions[st.session_state.current_question]["correct"]
                    check_answer(selected, correct)
                    st.rerun()
        else:
            is_last_question = st.session_state.current_question >= len(st.session_state.quiz_questions) - 1
            button_text = "See Results" if is_last_question else "Next Question"
            
            if st.button(button_text, type="primary", use_container_width=True):
                if is_last_question:
                    st.session_state.quiz_completed = True
                else:
                    st.session_state.current_question += 1
                    st.session_state.show_feedback = False
                    st.session_state.question_start_time = time.time()
                st.rerun()
    
    if st.session_state.show_feedback:
        answer_info = st.session_state.answers.get(st.session_state.current_question, {})
        if answer_info:
            if answer_info.get("timed_out"):
                st.warning("⏱️ Time expired!")
                st.info(f"The correct answer is: {answer_info['correct']}")
            elif answer_info["is_correct"]:
                st.success("Correct!")
            else:
                st.error(f"Incorrect! The correct answer is: {answer_info['correct']}")

def main():
    st.set_page_config(
        page_title="Quiz App",
        page_icon="🧠",
        layout="centered"
    )
    
    init_database()
    init_session_state()
    
    with st.sidebar:
        st.title("🧠 Quiz App")
        st.markdown("---")
        
        if st.button("🏠 Home", use_container_width=True):
            reset_quiz()
            st.session_state.page = "home"
            st.rerun()
        
        if st.button("🏆 Leaderboard", use_container_width=True):
            st.session_state.page = "leaderboard"
            st.rerun()
        
        if st.button("📝 Manage Questions", use_container_width=True):
            st.session_state.page = "manage"
            st.rerun()
        
        st.markdown("---")
        st.caption("Test your knowledge with trivia questions from various categories!")
    
    if st.session_state.page == "home":
        display_home()
    elif st.session_state.page == "quiz":
        if st.session_state.quiz_completed:
            display_results()
        else:
            display_quiz()
    elif st.session_state.page == "leaderboard":
        display_leaderboard()
    elif st.session_state.page == "manage":
        display_manage_questions()

if __name__ == "__main__":
    main()
