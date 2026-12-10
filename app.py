import streamlit as st
from datetime import date, timedelta
from modules.storage import Store
from modules.ai import GroqCoach
from modules.ui import (
    dashboard_page, planner_page, topics_page, examiner_page,
    writing_lab_page, knowledge_page, current_affairs_page,
    simulator_page, analytics_page, mistakes_page
)

st.set_page_config(page_title="EssayForge | CSS & CCE", page_icon="✍️", layout="wide")

def get_secret(name, default=""):
    try:
        return st.secrets.get(name, default)
    except Exception:
        return default

# Optional single-user password protection. Set APP_PASSWORD in secrets before public deployment.
app_password = get_secret("APP_PASSWORD", "")
if app_password:
    if not st.session_state.get("authenticated", False):
        st.title("🔐 EssayForge")
        entered = st.text_input("Application password", type="password")
        if st.button("Unlock", type="primary"):
            if entered == app_password:
                st.session_state.authenticated = True
                st.rerun()
            else:
                st.error("Incorrect password.")
        st.stop()

store = Store()
coach = GroqCoach(
    api_key=get_secret("GROQ_API_KEY", ""),
    model=get_secret("GROQ_MODEL", "openai/gpt-oss-120b")
)

st.sidebar.title("✍️ EssayForge")
st.sidebar.caption("Personal CSS / CCE Writing Academy")
pages = {
    "Dashboard": "dashboard",
    "Study planner": "planner",
    "Topic library": "topics",
    "AI examiner": "examiner",
    "Writing laboratory": "writing",
    "Knowledge bank": "knowledge",
    "Current affairs": "current",
    "Exam simulator": "simulator",
    "Progress analytics": "analytics",
    "Mistake notebook": "mistakes",
}
choice = st.sidebar.radio("Workspace", list(pages.keys()))
st.sidebar.divider()
st.sidebar.caption("One focused hour every day.")
if not coach.available:
    st.sidebar.warning("Groq is not configured. Add GROQ_API_KEY to use AI features.")
else:
    st.sidebar.success(f"AI connected · {coach.model}")
st.sidebar.caption("Your essays are stored in your configured database.")
st.sidebar.caption("Training scores are estimates, not official FPSC/SPSC marks.")

page = pages[choice]
if page == "dashboard":
    dashboard_page(store)
elif page == "planner":
    planner_page(store)
elif page == "topics":
    topics_page(store, coach)
elif page == "examiner":
    examiner_page(store, coach)
elif page == "writing":
    writing_lab_page(store, coach)
elif page == "knowledge":
    knowledge_page(store)
elif page == "current":
    current_affairs_page(store)
elif page == "simulator":
    simulator_page(store, coach)
elif page == "analytics":
    analytics_page(store)
elif page == "mistakes":
    mistakes_page(store)
