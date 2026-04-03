import os
import streamlit as st
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="Workout Plan Generator",
    page_icon="",
    layout="centered"
)

def get_api_key(key_name):
    """Get API key from Streamlit secrets (cloud) or environment variables (local)"""
    try:
        return st.secrets[key_name]
    except (KeyError, FileNotFoundError):
        return os.getenv(key_name)

gemini_api_key = get_api_key("GEMINI_API_KEY")

if not gemini_api_key:
    st.error(" No API key found. Please add GEMINI_API_KEY to your secrets or .env file.")
    st.stop()

genai.configure(api_key=gemini_api_key)

st.title(" Workout Plan Generator")
st.markdown("_Generate a customized workout plan based on your equipment and goals_")
st.divider()

equipment_input = st.text_input(
    "Enter your available equipment:",
    placeholder="e.g., dumbbells, resistance bands, pull-up bar, none (bodyweight)"
)

fitness_goal = st.selectbox(
    "Fitness Goal:",
    ["General Fitness", "Muscle Gain", "Weight Loss", "Endurance", "Flexibility"]
)

num_workouts = st.slider("Number of workout days to generate:", min_value=1, max_value=7, value=3)

if st.button("Generate Workout Plan", type="primary", use_container_width=True):
    if not equipment_input.strip():
        st.warning("Please enter your available equipment.")
    else:
        goal_note = f" The focus of the workouts should strictly be {fitness_goal}." if fitness_goal != "General Fitness" else ""

        prompt = f"""You are an expert personal trainer. The user has this equipment available: {equipment_input}.
Suggest exactly {num_workouts} distinct workout days using ONLY or MOSTLY this equipment.{goal_note}

For each workout day, provide:
1. **Workout Name / Focus**
2. **Equipment Used**
3. **Warm-up Routine**
4. **Exercises** (with sets, reps, and brief instructions)
5. **Estimated Duration**

Make the workouts distinct, safe, and suited to the given equipment."""

        with st.spinner(" Generating workout plan..."):
            try:
                model = genai.GenerativeModel("gemini-1.5-flash")
                response = model.generate_content(prompt)

                workout_content = response.text

                st.divider()
                st.markdown("###  Generated Workout Plan")
                st.markdown(workout_content)
                st.success(" Plan generated with Gemini AI")

            except Exception as e:
                error_msg = str(e).lower()
                if "api_key" in error_msg or "invalid" in error_msg or "unauthorized" in error_msg:
                    st.error(" Invalid API key. Please check your GEMINI_API_KEY.")
                elif "quota" in error_msg or "rate" in error_msg or "limit" in error_msg:
                    st.error(" Rate limit or quota exceeded. Please wait a moment and try again.")
                elif "network" in error_msg or "connection" in error_msg:
                    st.error(" Connection error. Please check your internet connection.")
                else:
                    st.error(f" Error generating plan: {str(e)}")

st.divider()
st.markdown(
    "<p style='text-align: center; color: gray; font-size: 12px;'>"
    "Powered by Gemini AI (Google)  Let's get fit! "
    "</p>",
    unsafe_allow_html=True
)
