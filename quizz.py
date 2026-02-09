import streamlit as st
import wikipedia
import os
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

# 🔑 Load Google API key
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
genai.configure(api_key=GOOGLE_API_KEY)

# 🎯 App Title
st.set_page_config(page_title="AI Quiz Generator", layout="centered")
st.title("History Quiz Maker")
st.markdown("Generate multiple-choice quizzes from Wikipedia summaries of historical topics.")

# 📥 User Input
topic = st.text_input("Enter a historical topic (e.g., Cold War, Partition of India):")
num_questions = st.selectbox("Select number of questions:", [3, 5, 7, 10], index=1)

# 📚 Fetch Wikipedia Summary
def get_wiki_summary(topic):
    try:
        summary = wikipedia.summary(topic, sentences=10)
        return summary
    except Exception as e:
        return f"Error fetching summary: {e}"

# 🤖 Generate Quiz using Gemini 2.5 Flash
def generate_quiz(summary, num_questions):
    prompt = f"""
    Based on the following historical summary, generate {num_questions} multiple-choice questions.
    Format each question like this:

    Q: <question text>
    A) <option>
    B) <option>
    C) <option>
    D) <option>
    Correct Answer: <letter>
    Explanation: <short explanation>

    Summary:
    {summary}
    """

    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(prompt)
    return response.text

# 🚀 Trigger Quiz Generation
if topic:
    # Generate quiz only once and store in session state
    if "quiz_text" not in st.session_state:
        with st.spinner("Fetching summary and generating quiz..."):
            summary = get_wiki_summary(topic)
            st.subheader("📘 Wikipedia Summary")
            st.write(summary)

            st.session_state.quiz_text = generate_quiz(summary, num_questions)

    quiz_text = st.session_state.quiz_text
    st.subheader("📝 Interactive Quiz")

    # Parse quiz text into questions
    questions = []
    current_q = {}
    for line in quiz_text.splitlines():
        line = line.strip()
        if line.startswith("Q:"):
            current_q = {"question": line[2:].strip(), "options": [], "answer": None, "explanation": ""}
        elif line.startswith(("A)", "B)", "C)", "D)")):
            current_q["options"].append(line)
        elif line.startswith("Correct Answer:"):
            current_q["answer"] = line.split(":")[1].strip()
        elif line.startswith("Explanation:"):
            current_q["explanation"] = line.split(":", 1)[1].strip()
            questions.append(current_q)  # finished one question

    # Collect answers
    user_answers = {}
    for i, q in enumerate(questions):
        st.write(f"**Q{i+1}: {q['question']}**")
        user_answers[i] = st.radio("Choose an answer:", q["options"], key=f"q{i}")

    # Submit all answers at once
    if st.button("Submit Quiz"):
        score = 0
        for i, q in enumerate(questions):
            correct_option = [opt for opt in q["options"] if opt.startswith(q["answer"])][0]
            if user_answers[i] == correct_option:
                st.success(f"Q{i+1}: ✅ Correct! {q['explanation']}")
                score += 1
            else:
                st.error(f"Q{i+1}: ❌ Wrong. Correct answer: {correct_option}\n{q['explanation']}")

        st.write(f"### Final Score: {score}/{len(questions)}")

        # Option to reset quiz
        if st.button("Retry Quiz"):
            del st.session_state.quiz_text
