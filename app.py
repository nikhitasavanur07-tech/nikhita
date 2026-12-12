import streamlit as st
import sqlite3
import hashlib
import re

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="AI Prompt Engineering Tutor",
    page_icon="🎓",
    layout="centered"
)

# ---------------- BACKGROUND DESIGN ----------------

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #0f172a, #312e81, #581c87);
    color: white;
}

h1, h2, h3, p, label, span {
    color: white !important;
}

.stButton button,
.stFormSubmitButton button {
    background: linear-gradient(90deg, #7c3aed, #a855f7);
    color: white !important;
    border-radius: 10px;
    border: none;
    font-weight: bold;
    padding: 10px 20px;
}

.stButton button:hover,
.stFormSubmitButton button:hover {
    background: #6d28d9;
    border: 1px solid white;
}

.stTextInput input,
.stTextArea textarea {
    background-color: white !important;
    color: black !important;
    border-radius: 8px;
}

[data-testid="stSidebar"] {
    background-color: #111827;
}

[data-testid="stMetric"] {
    background: rgba(255,255,255,0.12);
    padding: 15px;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)


# ---------------- DATABASE ----------------

conn = sqlite3.connect("users.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    username TEXT PRIMARY KEY,
    password TEXT NOT NULL
)
""")
conn.commit()


# ---------------- PASSWORD HASHING ----------------

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


# ---------------- SESSION STATE ----------------

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""

if "history" not in st.session_state:
    st.session_state.history = []


# ---------------- LOGIN / REGISTER ----------------

if not st.session_state.logged_in:

    st.title("🎓 AI Prompt Engineering Tutor")
    st.caption("Learn how to write clear and effective AI prompts.")

    choice = st.radio(
        "Select an option",
        ["Login", "Register"],
        horizontal=True
    )

    if choice == "Register":

        st.subheader("📝 Create Account")

        with st.form("register_form"):
            new_username = st.text_input("Enter Username")
            new_password = st.text_input(
                "Enter Password",
                type="password"
            )
            confirm_password = st.text_input(
                "Confirm Password",
                type="password"
            )

            register_button = st.form_submit_button("Register")

        if register_button:

            if not new_username.strip() or not new_password:
                st.error("Please enter username and password.")

            elif new_password != confirm_password:
                st.error("Passwords do not match.")

            else:
                try:
                    cursor.execute(
                        "INSERT INTO users VALUES (?, ?)",
                        (
                            new_username.strip(),
                            hash_password(new_password)
                        )
                    )
                    conn.commit()
                    st.success("Registration successful! Please login.")

                except sqlite3.IntegrityError:
                    st.error("Username already exists. Try another.")

    else:

        st.subheader("🔐 Login")

        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input(
                "Password",
                type="password"
            )

            login_button = st.form_submit_button("Login")

        if login_button:

            cursor.execute(
                "SELECT password FROM users WHERE username = ?",
                (username.strip(),)
            )

            result = cursor.fetchone()

            if result and result[0] == hash_password(password):

                st.session_state.logged_in = True
                st.session_state.username = username.strip()
                st.rerun()

            else:
                st.error("Invalid username or password.")


# ---------------- MAIN DASHBOARD ----------------

else:

    st.title("🎓 AI Prompt Engineering Tutor")

    st.write(
        f"Welcome, **{st.session_state.username}**!"
    )

    if st.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.rerun()

    st.divider()

    st.subheader("📚 How to Write a Good Prompt")

    with st.expander("View Prompt Writing Tips"):
        st.write("""
        1. Give a clear instruction.
        2. Add proper context.
        3. Mention your target audience.
        4. Include important details.
        5. Specify the required output format.
        """)

    st.divider()

    # ---------------- PROMPT INPUT ----------------

    st.subheader("✍️ Enter Your Prompt")

    category = st.selectbox(
        "Choose Prompt Category",
        ["Education", "Coding", "Writing", "Research", "General"]
    )

    prompt = st.text_area(
        "Write your prompt here:",
        height=150,
        placeholder="Example: Explain Python loops with simple examples."
    )

    # ---------------- GIBBERISH CHECK ----------------

    def is_gibberish(text):

        words = re.findall(r"[a-zA-Z]+", text.lower())

        if not words:
            return True

        if len(text.strip()) < 3:
            return True

        # Detect long repeated characters
        if re.search(r"(.)\1{4,}", text.lower()):
            return True

        # Detect unusually long consonant sequences
        if re.search(r"[bcdfghjklmnpqrstvwxyz]{6,}", text.lower()):
            return True

        # Very short random-looking input
        if len(words) == 1 and len(words[0]) >= 7:
            vowels = sum(
                1 for char in words[0] if char in "aeiou"
            )
            if vowels == 0:
                return True

        return False


    # ---------------- PROMPT ANALYSIS ----------------

    def analyze_prompt(text):

        if is_gibberish(text):
            return 0, [
                "Enter a meaningful prompt.",
                "Use clear words and instructions.",
                "Mention what you want the AI to do."
            ]

        words = text.lower().split()
        score = 0
        suggestions = []

        task_words = [
            "explain", "write", "create", "describe",
            "summarize", "compare", "develop", "solve",
            "give", "design", "analyze", "teach"
        ]

        audience_words = [
            "student", "beginner", "teacher",
            "developer", "children", "professional"
        ]

        detail_words = [
            "example", "step", "simple", "detailed",
            "with", "including", "because"
        ]

        format_words = [
            "list", "table", "bullet", "paragraph",
            "code", "points", "format"
        ]

        # Clear instruction: 25 marks
        if any(word in words for word in task_words):
            score += 25
        else:
            suggestions.append("Add a clear instruction.")

        # Context: 20 marks
        if len(words) >= 8:
            score += 20
        else:
            suggestions.append("Add more context to your prompt.")

        # Audience: 15 marks
        if any(word in words for word in audience_words):
            score += 15
        else:
            suggestions.append("Mention your target audience.")

        # Details: 20 marks
        if any(word in words for word in detail_words):
            score += 20
        else:
            suggestions.append("Include more specific details.")

        # Output format: 20 marks
        if any(word in words for word in format_words):
            score += 20
        else:
            suggestions.append("Mention the required output format.")

        return score, suggestions


    # ---------------- IMPROVED PROMPT ----------------

    def improve_prompt(text, category):

        return (
            f"Act as an expert in {category}. "
            f"{text.strip()} "
            "Explain clearly with relevant details and examples. "
            "Use simple language and organize the answer with headings and bullet points."
        )


    # ---------------- ANALYZE BUTTON ----------------

    if st.button("🔍 Analyze Prompt"):

        if not prompt.strip():
            st.warning("Please enter a prompt first.")

        else:

            score, suggestions = analyze_prompt(prompt)

            st.divider()
            st.subheader("📊 Prompt Analysis Result")

            st.metric("Prompt Score", f"{score}/100")

            st.progress(score / 100)

            if score == 0:
                st.error("This prompt appears unclear or meaningless.")

            elif score < 50:
                st.warning("Your prompt needs improvement.")

            elif score < 80:
                st.info("Good prompt! You can improve it further.")

            else:
                st.success("Excellent prompt!")

            st.subheader("💡 Suggestions")

            if suggestions:
                for suggestion in suggestions:
                    st.write("• " + suggestion)
            else:
                st.write("Your prompt includes all the scoring elements!")

            st.subheader("✨ Improved Prompt")

            improved = improve_prompt(prompt, category)

            st.code(improved, language="text")

            st.session_state.history.append({
                "prompt": prompt,
                "score": score,
                "category": category
            })


    # ---------------- PROMPT HISTORY ----------------

    st.divider()
    st.subheader("🕘 Prompt History")

    if st.session_state.history:

        for index, item in enumerate(
            reversed(st.session_state.history), start=1
        ):
            with st.expander(f"Prompt {index} - Score: {item['score']}/100"):
                st.write("**Category:**", item["category"])
                st.write("**Prompt:**", item["prompt"])
                st.write("**Score:**", item["score"], "/100")

        if st.button("🗑️ Clear History"):
            st.session_state.history = []
            st.success("History cleared!")

    else:
        st.info("No prompt history available yet.")


    # ---------------- FOOTER ----------------

    st.divider()

    st.caption(
        "🎓 AI Prompt Engineering Tutor | Learn • Practice • Improve"
    )


# ---------------- CLOSE DATABASE ----------------

conn.close()