import streamlit as st
from config import client
from pages import (
    upload_page,
    routine_page,
    health_analysis_page,
    diet_planning_page,
    exercise_guide_page,
    chatbot_page
)

# Initialize session state
if 'user_data' not in st.session_state:
    st.session_state.user_data = {}
if 'conversation' not in st.session_state:
    st.session_state.conversation = []
if 'daily_tracker' not in st.session_state:
    st.session_state.daily_tracker = {}
if 'goals' not in st.session_state:
    st.session_state.goals = {}
if 'current_page' not in st.session_state:
    st.session_state.current_page = 'upload'

def main():
    st.title("AI Weight Loss Coach")

    # Sidebar navigation
    pages = ["Upload Report", "Daily Routine", "Health Analysis", "Diet Planning", "Exercise Guide", "Chatbot"]
    page = st.sidebar.selectbox("Navigate", pages)

    if page == "Upload Report":
        upload_page()
    elif page == "Daily Routine":
        routine_page()
    elif page == "Health Analysis":
        health_analysis_page()
    elif page == "Diet Planning":
        diet_planning_page()
    elif page == "Exercise Guide":
        exercise_guide_page()
    elif page == "Chatbot":
        chatbot_page()

if __name__ == "__main__":
    main()
