import streamlit as st
import requests
import json
import os
from typing import List, Dict
from datetime import datetime
from datetime import datetime, timedelta

# Set page config
st.set_page_config(
    page_title="LeanAI - Your Fitness Companion",
    page_icon="💪",
    layout="wide"
)

# API Configuration
GEMINI_API_KEY = 'AIzaSyBPM5vKA2axOxfd2dj_AEvGP5u000VCWho'
GEMINI_API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={GEMINI_API_KEY}"
HEADERS = {"Content-Type": "application/json"}

# Common medical conditions
MEDICAL_CONDITIONS = [
    "None",
    "Diabetes",
    "Hypertension",
    "Heart Disease",
    "Obesity",
    "Asthma"
]


class FitnessPlanner:
    def __init__(self):
        self.exercise_db = self._load_exercise_db()
        self.food_db = self._load_food_db()
        self.user_profile = {}

    def _load_exercise_db(self) -> List[Dict]:
        """Load a basic exercise database"""
        return [
            {"name": "Push-ups", "muscles": ["chest", "triceps", "shoulders"], "equipment": "bodyweight",
             "difficulty": "beginner", "description": "Basic upper body exercise targeting chest and arms."},
            {"name": "Squats", "muscles": ["quads", "glutes", "hamstrings"], "equipment": "bodyweight",
             "difficulty": "beginner", "description": "Fundamental lower body exercise for leg strength."},
            {"name": "Plank", "muscles": ["core", "shoulders"], "equipment": "bodyweight", "difficulty": "beginner",
             "description": "Core strengthening exercise that also engages shoulders."},
        ]

    def _load_food_db(self) -> List[Dict]:
        """Load a basic food/nutrition database"""
        return [
            {"name": "Chicken Breast", "calories": 165, "protein": 31, "carbs": 0, "fat": 3.6, "category": "protein"},
            {"name": "Brown Rice", "calories": 216, "protein": 5, "carbs": 45, "fat": 1.8, "category": "carbohydrate"},
            {"name": "Avocado", "calories": 160, "protein": 2, "carbs": 9, "fat": 15, "category": "healthy fat"},
        ]

    def set_user_profile(self, profile: Dict):
        """Set the user profile data"""
        self.user_profile = profile

    def generate_workout(self, params: Dict) -> Dict:
        """Generate workout plan with better error handling"""
        try:
            # Merge user profile with workout-specific params
            full_params = {**self.user_profile, **params}
            prompt = self._build_workout_prompt(full_params)
            response = self._call_gemini_api(prompt)

            if "error" in response:
                return response

            # Try to parse the response
            parsed = self._parse_response(response)
            if not isinstance(parsed, dict):
                return {"error": "Invalid workout plan format received"}
            return parsed
        except Exception as e:
            return {"error": f"Workout generation failed: {str(e)}"}

    def generate_nutrition_plan(self) -> Dict:
        """Generate nutrition plan with better error handling"""
        try:
            prompt = self._build_nutrition_prompt(self.user_profile)
            response = self._call_gemini_api(prompt)

            if "error" in response:
                return response

            # Try to parse the response
            parsed = self._parse_response(response)
            if not isinstance(parsed, dict):
                return {"error": "Invalid nutrition plan format received"}
            return parsed
        except Exception as e:
            return {"error": f"Nutrition plan generation failed: {str(e)}"}

    def _build_workout_prompt(self, params: Dict) -> str:
        """Build more specific workout prompt with medical conditions"""
        return f"""Please generate a detailed workout plan in JSON format with the following structure:
        {{
            "workout_name": "string",
            "description": "string",
            "weekly_schedule": [
                {{
                    "day": "string",
                    "focus": "string",
                    "exercises": [
                        {{
                            "name": "string",
                            "sets": "number",
                            "reps": "string",
                            "rest": "string",
                            "instructions": "string"
                        }}
                    ]
                }}
            ],
            "estimated_calorie_burn": "string"
        }}

        User Profile:
        - Age: {params.get('age', 30)}
        - Gender: {params.get('gender', 'male')}
        - Weight: {params.get('weight', 70)} kg
        - Height: {params.get('height', 175)} cm
        - Workout Preference: {params.get('workout_type', 'Gym')}
        - Medical Conditions: {params.get('medical_conditions', 'none')}

        Workout Parameters:
        - Goal: {params.get('goal', 'general fitness')}
        - Duration: {params.get('duration', 30)} minutes per session
        - Days per week: {params.get('days_per_week', 3)}
        - Difficulty: {params.get('difficulty', 'beginner')}

        Please make the exercises appropriate for the user's profile, preferences, and medical conditions.
        Return ONLY the JSON object, without any additional text or markdown formatting.
        """

    def _build_nutrition_prompt(self, params: Dict) -> str:
        """Build more specific nutrition prompt"""
        return f"""Please generate a detailed nutrition plan in JSON format with this structure:
        {{
            "daily_nutrition": {{
                "calories": "number",
                "protein": "number",
                "carbohydrates": "number",
                "fat": "number"
            }},
            "meal_plan": [
                {{
                    "name": "string",
                    "time": "string",
                    "calories": "number",
                    "ingredients": ["string"],
                    "instructions": "string"
                }}
            ],
            "hydration_advice": "string",
            "nutrition_notes": "string"
        }}

        User Profile:
        - Age: {params.get('age', 30)}
        - Gender: {params.get('gender', 'male')}
        - Weight: {params.get('weight', 70)} kg
        - Height: {params.get('height', 175)} cm
        - Country: {params.get('country', 'USA')}
        - State: {params.get('state', 'California')}
        - Dietary Preference: {params.get('diet', 'balanced')}
        - Medical Conditions: {params.get('medical_conditions', 'none')}
        - Activity Level: {params.get('activity', 'moderate')}
        - Goal: {params.get('goal', 'maintain')}
        - Allergies: {params.get('allergies', 'none')}
        - Meals per day: {params.get('meals', 3)}

        Important:
        1. Consider any medical conditions when creating the meal plan
        2. Include specific portion sizes and preparation instructions
        3. Add any important nutrition notes related to medical conditions
        4. Make recommendations culturally appropriate for the user's location

        Return ONLY the JSON object, without any additional text or markdown formatting.
        """

    def _call_gemini_api(self, prompt: str) -> Dict:
        """Improved API call with better error handling"""
        try:
            data = {
                "contents": [{
                    "parts": [{
                        "text": prompt
                    }]
                }],
                "generationConfig": {
                    "responseMimeType": "application/json"
                }
            }

            response = requests.post(
                GEMINI_API_URL,
                headers=HEADERS,
                json=data,
                timeout=30
            )

            # Check for HTTP errors
            response.raise_for_status()

            # Parse JSON response
            result = response.json()

            # Check for API errors
            if "candidates" not in result or not result["candidates"]:
                return {"error": "No valid response from API"}

            return result

        except requests.exceptions.RequestException as e:
            return {"error": f"API request failed: {str(e)}"}
        except json.JSONDecodeError as e:
            return {"error": f"Failed to decode API response: {str(e)}"}

    def _parse_response(self, response: Dict) -> Dict:
        """More robust response parsing"""
        try:
            # Get the text content from the response
            text_response = response["candidates"][0]["content"]["parts"][0]["text"]

            # Clean the response (remove markdown code blocks if present)
            clean_response = text_response.strip().replace('```json', '').replace('```', '').strip()

            # Parse the JSON
            return json.loads(clean_response)

        except KeyError as e:
            return {"error": f"Missing expected field in response: {str(e)}"}
        except json.JSONDecodeError as e:
            return {"error": f"Failed to parse response: {str(e)}"}


# Initialize planner
planner = FitnessPlanner()

# Mock data for testing when API fails
MOCK_WORKOUT = {
    "workout_name": "Beginner Full Body Routine",
    "description": "A simple full body workout for beginners using bodyweight exercises.",
    "weekly_schedule": [
        {
            "day": "Monday",
            "focus": "Full Body",
            "exercises": [
                {
                    "name": "Push-ups",
                    "sets": 3,
                    "reps": "10-12",
                    "rest": "60s",
                    "instructions": "Start in plank position, lower body keeping elbows at 45 degrees, push back up."
                }
            ]
        }
    ],
    "estimated_calorie_burn": "200-300 calories per session"
}

MOCK_NUTRITION = {
    "daily_nutrition": {
        "calories": 2200,
        "protein": 150,
        "carbohydrates": 250,
        "fat": 80
    },
    "meal_plan": [
        {
            "name": "Scrambled Eggs with Toast",
            "time": "Breakfast",
            "calories": 500,
            "ingredients": ["2 eggs", "1 slice whole wheat bread", "1 tsp olive oil"],
            "instructions": "Scramble eggs in pan with oil, toast bread, serve together."
        }
    ],
    "hydration_advice": "Drink at least 2L of water throughout the day",
    "nutrition_notes": "If you have diabetes, monitor your carb intake carefully."
}


# App UI
def main():
    st.title("💪 LeanAI ")
    st.subheader("Like a gym buddy, but without the judgment.")

    # Add toggle for using mock data
    use_mock_data = st.sidebar.checkbox("Use mock data (if API fails)", value=False)

    # Initialize session state variables
    if 'user_profile' not in st.session_state:
        st.session_state.user_profile = {}
    if 'profile_completed' not in st.session_state:
        st.session_state.profile_completed = False
    if 'workout_history' not in st.session_state:
        st.session_state.workout_history = []
    if 'nutrition_history' not in st.session_state:
        st.session_state.nutrition_history = []
    if 'progress_data' not in st.session_state:
        st.session_state.progress_data = {
            "weight": [],
            "body_fat": [],
            "dates": []
        }

    tab1, tab2, tab3, tab4 = st.tabs(
        ["👤 User Profile", "🏋️ Workout Planner", "🍎 Nutrition Planner", "📊 Progress Tracker"])

    with tab1:
        st.header("User Profile")
        with st.form("user_profile_form"):
            col1, col2 = st.columns(2)
            with col1:
                name = st.text_input("Full Name*", help="Required field")
                age = st.number_input("Age*", min_value=12, max_value=100, value=30)
                gender = st.radio("Gender*", ["Male", "Female", "Other"], index=0)
                weight = st.number_input("Weight (kg)*", min_value=30, max_value=200, value=70)
                height = st.number_input("Height (cm)*", min_value=100, max_value=250, value=175)
            with col2:
                country = st.text_input("Country", value="USA")
                state = st.text_input("State/Region", value="California")
                diet = st.selectbox("Dietary Preference",
                                    ["Balanced", "Vegetarian", "Vegan", "Keto", "Low-Carb", "Mediterranean"],
                                    index=0)
                medical_conditions = st.multiselect("Medical Conditions", MEDICAL_CONDITIONS, default=["None"])
                workout_type = st.selectbox("Workout Type Preference", ["Gym", "Home", "Yoga"], index=0)

            submitted = st.form_submit_button("Save Profile")

            if submitted:
                if not name:
                    st.error("Please enter your name to complete your profile")
                else:
                    st.session_state.user_profile = {
                        "name": name,
                        "age": age,
                        "gender": gender.lower(),
                        "weight": weight,
                        "height": height,
                        "country": country,
                        "state": state,
                        "diet": diet.lower(),
                        "medical_conditions": ", ".join(medical_conditions) if medical_conditions else "none",
                        "workout_type": workout_type.lower(),
                        "join_date": datetime.now().strftime("%Y-%m-%d")
                    }
                    st.session_state.profile_completed = True
                    planner.set_user_profile(st.session_state.user_profile)
                    st.success("Profile saved successfully!")

    # Show warning for other tabs if profile not completed
    for tab in [tab2, tab3, tab4]:
        if not st.session_state.profile_completed:
            with tab:
                st.warning("Please complete your user profile first to access this section!")

    # Only show content for other tabs if profile is completed
    if st.session_state.profile_completed:
        with tab2:
            st.header("Because one sweat just isn't enough.")
            with st.form("workout_form"):
                col1, col2 = st.columns(2)
                with col1:
                    goal = st.selectbox("Fitness Goal",
                                        ["Build Muscle", "Lose Weight", "Improve Endurance", "General Fitness"])
                    days = st.slider("Days Per Week", 1, 7, 3)
                with col2:
                    duration = st.slider("Session Duration (minutes)", 15, 120, 45)
                    difficulty = st.select_slider("Difficulty", ["Beginner", "Intermediate", "Advanced"])

                submitted = st.form_submit_button("Generate Workout Plan")

            if submitted:
                if use_mock_data:
                    workout = MOCK_WORKOUT
                    st.warning("Using mock data - not calling real API")
                else:
                    with st.spinner("Creating your personalized workout plan..."):
                        params = {
                            "goal": goal,
                            "duration": duration,
                            "difficulty": difficulty,
                            "days_per_week": days
                        }
                        workout = planner.generate_workout(params)

                if "error" in workout:
                    st.error(f"Error: {workout['error']}")
                    st.info("Try using mock data option if API keeps failing")
                else:
                    st.session_state.workout_history.append({
                        "date": datetime.now().strftime("%Y-%m-%d"),
                        "plan": workout
                    })

                    st.success("Your Workout Plan")
                    st.subheader(workout.get("workout_name", "Personalized Workout"))
                    st.write(workout.get("description", ""))

                    st.divider()
                    st.subheader("Weekly Schedule")
                    for day in workout.get("weekly_schedule", []):
                        with st.expander(f"Day {day.get('day', '')}: {day.get('focus', '')}"):
                            for exercise in day.get("exercises", []):
                                st.markdown(f"**{exercise.get('name', '')}**")
                                st.write(
                                    f"Sets: {exercise.get('sets', '')} | Reps: {exercise.get('reps', '')} | Rest: {exercise.get('rest', '')}")
                                st.caption(exercise.get("instructions", ""))

                    st.divider()
                    st.subheader("Estimated Calorie Burn")
                    st.write(f"🔥 {workout.get('estimated_calorie_burn', 'N/A')} calories per session")

        with tab3:
            st.header("Serving you nutrition that slaps.")
            with st.form("nutrition_form"):
                col1, col2 = st.columns(2)
                with col1:
                    activity = st.selectbox("Activity Level",
                                            ["Sedentary", "Lightly Active", "Moderately Active", "Very Active",
                                             "Extremely Active"],
                                            index=2)
                    goal = st.selectbox("Nutrition Goal", ["Lose Weight", "Maintain Weight", "Gain Muscle"], index=1)
                with col2:
                    allergies = st.text_input("Food Allergies/Intolerances (comma separated)", "")
                    meals = st.slider("Meals Per Day", 1, 6, 3)

                submitted = st.form_submit_button("Generate Nutrition Plan")

            if submitted:
                # Update profile with form-specific data
                updated_profile = {
                    **st.session_state.user_profile,
                    "activity": activity.lower(),
                    "goal": goal.lower(),
                    "allergies": allergies,
                    "meals": meals
                }
                planner.set_user_profile(updated_profile)

                if use_mock_data:
                    nutrition = MOCK_NUTRITION
                    st.warning("Using mock data - not calling real API")
                else:
                    with st.spinner("Creating your personalized nutrition plan..."):
                        nutrition = planner.generate_nutrition_plan()

                if "error" in nutrition:
                    st.error(f"Error: {nutrition['error']}")
                    st.info("Try using mock data option if API keeps failing")
                else:
                    st.session_state.nutrition_history.append({
                        "date": datetime.now().strftime("%Y-%m-%d"),
                        "plan": nutrition
                    })

                    st.success("Your Nutrition Plan")

                    st.subheader("Daily Nutrition Targets")
                    cols = st.columns(4)
                    cols[0].metric("Calories", nutrition.get("daily_nutrition", {}).get("calories", "N/A"))
                    cols[1].metric("Protein (g)", nutrition.get("daily_nutrition", {}).get("protein", "N/A"))
                    cols[2].metric("Carbs (g)", nutrition.get("daily_nutrition", {}).get("carbohydrates", "N/A"))
                    cols[3].metric("Fat (g)", nutrition.get("daily_nutrition", {}).get("fat", "N/A"))

                    st.divider()
                    st.subheader("Meal Plan")
                    for meal in nutrition.get("meal_plan", []):
                        with st.expander(f"🍽️ {meal.get('name', 'Meal')}"):
                            st.markdown(f"**{meal.get('calories', 'N/A')} calories**")
                            st.write(f"⏰ {meal.get('time', '')}")
                            st.markdown("**Ingredients:**")
                            for ing in meal.get("ingredients", []):
                                st.write(f"- {ing}")
                            st.markdown("**Instructions:**")
                            st.write(meal.get("instructions", ""))

                    st.divider()
                    st.subheader("Hydration Advice")
                    st.write(nutrition.get("hydration_advice", "Drink at least 2L of water daily"))

                    # Show nutrition notes for medical conditions
                    if "nutrition_notes" in nutrition:
                        st.divider()
                        st.subheader("Important Nutrition Notes")
                        st.info(nutrition["nutrition_notes"])

        with tab4:
            st.header("📊 Your Weight Tracker")

            # Add current weight
            with st.expander("➕ Add Today's Weight", expanded=True):
                with st.form("weight_form"):
                    current_weight = st.number_input("Today's Weight (kg)",
                                                     min_value=30.0,
                                                     max_value=200.0,
                                                     value=float(st.session_state.user_profile.get("weight", 70.0)),
                                                     step=0.1,
                                                     key="current_weight_input")

                    submitted = st.form_submit_button("Save Weight")
                    if submitted:
                        # Update weight in profile
                        st.session_state.user_profile["weight"] = current_weight

                        # Add to progress data
                        st.session_state.progress_data["weight"].append(current_weight)
                        st.session_state.progress_data["dates"].append(datetime.now().strftime("%Y-%m-%d"))
                        st.success("Weight saved successfully!")

            # Show progress chart if we have data
            if len(st.session_state.progress_data["dates"]) > 0:
                st.subheader("Your Weight Journey")

                # Create a more comprehensive chart with goals and annotations
                chart_data = {
                    "Date": st.session_state.progress_data["dates"],
                    "Weight (kg)": st.session_state.progress_data["weight"]
                }

                st.line_chart(
                    data=chart_data,
                    x="Date",
                    y="Weight (kg)",
                    height=400
                )

                # Calculate and display progress metrics
                if len(st.session_state.progress_data["weight"]) > 1:
                    weight_change = st.session_state.progress_data["weight"][-1] - \
                                    st.session_state.progress_data["weight"][0]
                    days_tracked = len(st.session_state.progress_data["dates"])
                    avg_change = weight_change / (days_tracked - 1) if days_tracked > 1 else 0

                    col1, col2 = st.columns(2)
                    col1.metric(
                        "Total Change",
                        f"{weight_change:.1f} kg",
                        "↓ Losing weight" if weight_change < 0 else "↑ Gaining weight"
                    )
                    col2.metric(
                        "Average Daily Change",
                        f"{avg_change:.2f} kg/day",
                        "Good progress!" if (avg_change < 0 and st.session_state.user_profile.get(
                            "goal") == "lose weight") else "Monitor intake"
                    )

                    # Add weight prediction based on current trend
                    if days_tracked > 7:  # Only show prediction if we have enough data
                        with st.expander("📈 Weight Projection (next 30 days)"):
                            projected_dates = []
                            projected_weights = []

                            # Generate projection
                            for i in range(30):
                                date = (datetime.now() + timedelta(days=i)).strftime("%Y-%m-%d")
                                weight = st.session_state.progress_data["weight"][-1] + (avg_change * i)
                                projected_dates.append(date)
                                projected_weights.append(weight)

                            # Create projection chart
                            projection_data = {
                                "Date": st.session_state.progress_data["dates"] + projected_dates,
                                "Weight (kg)": st.session_state.progress_data["weight"] + projected_weights,
                                "Type": ["Actual"] * len(st.session_state.progress_data["dates"]) + ["Projected"] * len(
                                    projected_dates)
                            }

                            st.line_chart(
                                data=projection_data,
                                x="Date",
                                y="Weight (kg)",
                                color="Type",
                                height=400
                            )

                            st.info(f"At this rate, you'll reach {projected_weights[-1]:.1f} kg in 30 days")

            # Show workout and nutrition history
            st.subheader("Your Fitness History")

            if st.session_state.workout_history:
                with st.expander("🏋️ Workout History"):
                    for workout in reversed(st.session_state.workout_history):
                        st.markdown(f"**{workout['date']}**: {workout['plan'].get('workout_name', 'Workout')}")
                        st.write(f"🔥 {workout['plan'].get('estimated_calorie_burn', 'N/A')} calories burned")
                        st.write("---")

            if st.session_state.nutrition_history:
                with st.expander("🍎 Nutrition History"):
                    for nutrition in reversed(st.session_state.nutrition_history):
                        st.markdown(f"**{nutrition['date']}**: Nutrition Plan")
                        st.write(f"🍽️ {nutrition['plan'].get('daily_nutrition', {}).get('calories', 'N/A')} calories")
                        st.write("---")

            if not st.session_state.progress_data["dates"]:
                st.info("Start tracking your weight by adding your first measurement above")


if __name__ == "__main__":
    main()