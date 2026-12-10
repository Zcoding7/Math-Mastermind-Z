import io
import streamlit as st
from groq_helper import generate_response

SYSTEM_PROMPT = """You are a Math Mastermind. For every math problem:
1) Show step-by-step solution 2) Explain reasoning 3) Give alternate method if possible
4) Verify answer if possible 5) Use proper notation 6) Break complex problems into parts
Format: Problem → Steps → **Final Answer** → Concepts used. Be precise and educational.
"""

def math_generate(problem: str, level: str, temperature: float = 0.1, max_tokens: int = 1024, custom_key: str = "") -> str:
    prompt = f"{SYSTEM_PROMPT}\n\nMath Problem ({level}): {problem}"
    return generate_response(prompt, temperature=temperature, max_tokens=max_tokens, custom_key=custom_key)

def export_txt(history) -> io.BytesIO:
    txt = "\n\n" + ("=" * 50) + "\n\n"
    formatted = txt.join([f"Q{i} [{h['level']}]: {h['q']}\n\nA{i}:\n{h['a']}" for i, h in enumerate(history, 1)])
    return io.BytesIO(formatted.encode("utf-8"))

def setup_ui():
    st.set_page_config(page_title="Math Mastermind", page_icon="📲", layout="centered")

    st.sidebar.header("⚙️ Settings")
    default_key = ""
    try:
        default_key = st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        default_key = ""

    user_api_key = st.sidebar.text_input(
        "Groq API Key",
        value=default_key,
        type="password"
    )
    temperature = st.sidebar.slider("Temperature", 0.0, 1.0, 0.1, 0.1)
    max_tokens = st.sidebar.slider("Max Tokens", 256, 4096, 1500, 128)

    st.title("📲 Math Mastermind")
    st.write("Solve any math problem with detailed step-by-step explanations.")

    with st.expander("📌 Examples"):
        st.markdown(
            '- Algebra: "Solve 2x² + 5x − 3 = 0"\n'
            '- Calculus: "Derivative of sin(x²) + ln(x)"\n'
            '- Geometry: "Area of triangle (0,0),(3,4),(6,0)"\n'
            '- Probability: "P(sum=7 with two dice)"'
        )

    st.session_state.setdefault("history", [])
    st.session_state.setdefault("k", 0)

    col1, col2 = st.columns([1, 2])
    with col1:
        if st.button("🧹 Clear History"):
            st.session_state.history = []
            st.session_state.k += 1
            st.rerun()

    with col2:
        if st.session_state.history:
            st.download_button(
                label="📤 Export Solutions (.txt)",
                data=export_txt(st.session_state.history),
                file_name="Math_Mastermind_Solutions.txt",
                mime="text/plain"
            )

    st.divider()

    level = st.selectbox(
        "Select Difficulty / Education Level",
        ["Elementary / Middle School", "High School (Grades 9–12)", "University / College", "Competition Math"]
    )

    problem = st.text_area(
        "Enter your math problem:",
        placeholder="e.g., Solve 2x² + 5x - 3 = 0",
        height=110,
        key=f"problem_input_{st.session_state.k}"
    )

    if st.button("🧮 Solve Step-by-Step", type="primary", use_container_width=True):
        if not problem.strip():
            st.warning("Please enter a math problem first.")
        else:
            with st.spinner("Solving step-by-step..."):
                solution = math_generate(
                    problem.strip(),
                    level=level,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    custom_key=user_api_key
                )
            st.session_state.history.insert(0, {
                "level": level,
                "q": problem.strip(),
                "a": solution
            })
            st.session_state.k += 1
            st.rerun()

    if st.session_state.history:
        st.divider()
        st.subheader("📚 Solved Problems")
        for i, item in enumerate(st.session_state.history, 1):
            with st.container(border=True):
                st.markdown(f"**Problem {i}** (`{item['level']}`): {item['q']}")
                st.markdown(item["a"])

if __name__ == "__main__":
    setup_ui()
