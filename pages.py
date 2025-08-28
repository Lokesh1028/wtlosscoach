import streamlit as st
from PIL import Image
from ai_functions import extract_inbody_data, get_comprehensive_health_analysis, get_nutrition_recommendations, get_exercise_recommendations, gpt_mini_query

def upload_page():
    st.header("Upload Your InBody Report")

    uploaded_file = st.file_uploader("Choose an image of your InBody report", type=["png", "jpg", "jpeg"])

    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        st.image(image, caption="Uploaded Report", width=800)

        if st.button("Extract Data"):
            with st.spinner("Extracting data..."):
                data = extract_inbody_data(image)
                if "error" not in data:
                    st.session_state.user_data.update(data)
                    st.success("Data extracted successfully!")
                    st.json(data)
                    st.session_state.current_page = 'routine'
                else:
                    st.error(f"❌ Extraction Failed: {data['error']}")
                    if "raw_content" in data:
                        with st.expander("🔍 Debug Information (Raw API Response)"):
                            st.code(data["raw_content"], language="json")
                            st.info("💡 This shows the raw response from the AI. If it's not JSON format, the extraction prompt may need adjustment.")

def routine_page():
    st.header("Tell Me About Your Daily Routine")

    if not st.session_state.user_data:
        st.warning("Please upload your InBody report first.")
        return

    st.write("Let's get to know your daily habits to provide better recommendations.")

    # Collect routine information
    food_routine = st.text_area("Describe your typical daily food intake (breakfast, lunch, dinner, snacks)")
    exercise_routine = st.text_area("Describe your daily exercise or physical activities")

    if st.button("Save Routine"):
        st.session_state.user_data.update({
            "food_routine": food_routine,
            "exercise_routine": exercise_routine
        })
        st.success("Routine saved!")
        st.session_state.current_page = 'health_analysis'

def health_analysis_page():
    st.header("🏥 Health Analysis & Recommendations")

    if not st.session_state.user_data:
        st.warning("Please complete the previous steps first.")
        return

    data = st.session_state.user_data
    
    # Debug: Show what data we have
    st.write("**Debug - Available data keys:**", list(data.keys()) if data else "No data")
    
    # Display extracted data
    st.subheader("📊 Your InBody Metrics")
    st.json(data)

    # Find abnormal values using AI analysis
    st.subheader("⚠️ Abnormal Values Analysis")

    # Prepare data for AI analysis
    analysis_data = {
        "metrics": data,
        "personal_info": {
            "age": data.get('age', 'N/A'),
            "gender": data.get('gender', 'N/A'),
            "height": data.get('height', 'N/A')
        }
    }

    if st.button("🔍 Analyze for Abnormal Values", type="primary"):
        with st.spinner("AI analyzing your InBody metrics for abnormalities..."):
            # Check if data contains error
            if "error" in data:
                st.error(f"❌ Cannot analyze data due to extraction error: {data['error']}")
                return
            
            # Validate that we have essential data
            essential_keys = ['age', 'gender', 'weight', 'bmi', 'body_fat_percentage']
            available_keys = [key for key in essential_keys if key in data and data.get(key) not in [None, 'N/A']]
            missing_keys = [key for key in essential_keys if key not in available_keys]
            
            # Debug: Show what data we have before analysis
            st.write("**Debug - Data for analysis:**", {k: v for k, v in data.items() if k in essential_keys})
            
            abnormal_analysis = get_comprehensive_health_analysis(data)

            st.success("Analysis complete!")

            # Display analysis in an expandable section
            with st.expander("📋 Comprehensive Health Analysis", expanded=True):
                st.write(abnormal_analysis)

    # Quick manual checks as fallback
    st.subheader("⚡ Quick Health Indicators")
    quick_checks = []

    # Body fat percentage check
    if data.get('body_fat_percentage') != 'N/A':
        try:
            bf_percent = float(data.get('body_fat_percentage', 0))
            if data.get('gender') == 'Male' and bf_percent > 25:
                quick_checks.append(f"⚠️ High body fat: {bf_percent}% (Normal: <25%)")
            elif data.get('gender') == 'Female' and bf_percent > 32:
                quick_checks.append(f"⚠️ High body fat: {bf_percent}% (Normal: <32%)")
            else:
                quick_checks.append(f"✅ Body fat: {bf_percent}% (Normal range)")
        except (ValueError, TypeError):
            pass

    # BMI check
    if data.get('bmi') != 'N/A':
        try:
            bmi = float(data.get('bmi', 0))
            if bmi < 18.5:
                quick_checks.append(f"⚠️ Underweight BMI: {bmi} (Normal: 18.5-24.9)")
            elif bmi > 25:
                quick_checks.append(f"⚠️ Overweight BMI: {bmi} (Normal: 18.5-24.9)")
            else:
                quick_checks.append(f"✅ BMI: {bmi} (Normal range)")
        except (ValueError, TypeError):
            pass

    # Visceral fat check
    if data.get('visceral_fat_level') != 'N/A':
        try:
            vf_level = int(data.get('visceral_fat_level', 0))
            if vf_level > 10:
                quick_checks.append(f"⚠️ High visceral fat: {vf_level} (Normal: <10)")
            else:
                quick_checks.append(f"✅ Visceral fat: {vf_level} (Normal range)")
        except (ValueError, TypeError):
            pass

    # Display quick checks
    if quick_checks:
        for check in quick_checks:
            if "⚠️" in check:
                st.warning(check)
            else:
                st.success(check)
    else:
        st.info("No quick health indicators available from current data.")

    # Activity recommendations
    st.subheader("💪 Personalized Activity Recommendations")
    context = f"Age: {data.get('age', 'N/A')}, Gender: {data.get('gender', 'N/A')}, Body Fat: {data.get('body_fat_percentage', 'N/A')}%, Current Weight: {data.get('weight', 'N/A')}kg, Target Weight: {data.get('target_weight', 'N/A')}kg"
    activities = gpt_mini_query("Recommend daily activities to lose body fat while maintaining muscle mass. Provide specific, actionable recommendations.", context)
    st.write(activities)

    # Goal setting
    st.subheader("🎯 Weight Loss Goals & Cycles")
    current_weight = data.get('weight', 70)
    target = data.get('target_weight', 65)

    if current_weight != 'N/A' and target != 'N/A':
        try:
            current_weight = float(current_weight)
            target = float(target)
            total_loss = current_weight - target

            if total_loss > 0:
                cycles = max(1, int(total_loss / 2))  # 2kg per cycle
                st.write(f"📈 **Total weight to lose: {total_loss}kg**")
                st.write(f"🔄 **Recommended cycles: {cycles}** (2kg per cycle for sustainable progress)")

                for i in range(cycles):
                    cycle_target = current_weight - (i+1)*2
                    if cycle_target < target:
                        cycle_target = target
                    st.write(f"**Cycle {i+1}:** Reach {cycle_target}kg")
            else:
                st.success("🎉 You're already at or below your target weight!")
        except (ValueError, TypeError):
            st.info("Unable to calculate goals with current data.")
    else:
        st.info("Please ensure weight and target weight are available in your InBody report.")

def diet_planning_page():
    st.header("🍎 Diet Planning & Nutrition Guide")

    if not st.session_state.user_data:
        st.warning("Please complete the previous steps first.")
        return

    data = st.session_state.user_data

    # Comprehensive nutrition analysis
    st.subheader("🥗 Personalized Nutrition Analysis")
    if st.button("🔍 Get Nutrition Recommendations", type="primary"):
        with st.spinner("Analyzing your nutrition needs..."):
            nutrition_analysis = get_nutrition_recommendations(data)
            st.success("Nutrition analysis complete!")
            with st.expander("📋 Comprehensive Nutrition Plan", expanded=True):
                st.write(nutrition_analysis)

    # Quick food recommendations
    st.subheader("🥗 Quick Food Guide")
    food_context = f"Food routine: {data.get('food_routine', '')}, Current weight: {data.get('weight', 'N/A')}, Target: {data.get('target_weight', 'N/A')}, Age: {data.get('age', 'N/A')}, Gender: {data.get('gender', 'N/A')}"

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("✅ Foods to EAT")
        foods_to_eat = gpt_mini_query("Suggest specific foods to eat for weight loss, focusing on Indian cuisine and healthy options.", food_context)
        st.write(foods_to_eat)

    with col2:
        st.subheader("❌ Foods to AVOID")
        foods_to_avoid = gpt_mini_query("Suggest specific foods to avoid for weight loss, considering Indian cuisine preferences.", food_context)
        st.write(foods_to_avoid)

    # Diet plan generator
    st.subheader("📋 Weekly Diet Plan")
    if st.button("🍽️ Generate Diet Plan", type="primary"):
        with st.spinner("Creating your personalized diet plan..."):
            diet_plan = gpt_mini_query("Create a detailed weekly diet plan with Indian foods for weight loss. Include breakfast, lunch, dinner, and snacks for 7 days.", food_context)
            st.success("Diet plan generated!")
            st.write(diet_plan)

def exercise_guide_page():
    st.header("🏃 Exercise Guide & Daily Tracker")

    if not st.session_state.user_data:
        st.warning("Please complete the previous steps first.")
        return

    data = st.session_state.user_data

    # Comprehensive exercise analysis
    st.subheader("💪 Personalized Exercise Program")
    if st.button("🏋️ Get Exercise Recommendations", type="primary"):
        with st.spinner("Designing your personalized exercise program..."):
            exercise_analysis = get_exercise_recommendations(data)
            st.success("Exercise program designed!")
            with st.expander("📋 Complete Exercise Program", expanded=True):
                st.write(exercise_analysis)

    # Quick exercise tips
    st.subheader("💪 Quick Exercise Guide")
    exercise_context = f"Current exercise routine: {data.get('exercise_routine', '')}, Age: {data.get('age', 'N/A')}, Gender: {data.get('gender', 'N/A')}, Body Fat: {data.get('body_fat_percentage', 'N/A')}%, Target Weight: {data.get('target_weight', 'N/A')}kg"
    exercise_rec = gpt_mini_query("Provide detailed exercise recommendations including cardio, strength training, and flexibility exercises.", exercise_context)
    st.write(exercise_rec)

    # Daily activity tracker
    st.subheader("📝 Daily Activity Tracker")
    st.write("Track your daily activities and stay motivated!")

    # Default activities
    default_activities = [
        "30 min cardio (walking, running, cycling)",
        "Strength training (bodyweight exercises)",
        "Walk 10,000 steps",
        "Healthy meal prep",
        "Stretching/Yoga (15 min)",
        "Drink 8 glasses of water"
    ]

    # Allow custom activities
    if 'custom_activities' not in st.session_state:
        st.session_state.custom_activities = []

    col1, col2 = st.columns([3, 1])

    with col1:
        new_activity = st.text_input("Add custom activity:", key="new_activity")
        if st.button("➕ Add Activity") and new_activity:
            st.session_state.custom_activities.append(new_activity)
            st.rerun()

    with col2:
        if st.button("🔄 Reset All"):
            st.session_state.daily_tracker = {}
            st.session_state.custom_activities = []
            st.rerun()

    # Combine default and custom activities
    all_activities = default_activities + st.session_state.custom_activities

    # Display tracker
    completed_count = 0
    total_activities = len(all_activities)

    for activity in all_activities:
        if activity not in st.session_state.daily_tracker:
            st.session_state.daily_tracker[activity] = False

        done = st.checkbox(activity, key=f"tracker_{activity}")
        st.session_state.daily_tracker[activity] = done

        if done:
            completed_count += 1

    # Progress bar
    if total_activities > 0:
        progress = completed_count / total_activities
        st.progress(progress)
        st.write(f"🎯 **Progress: {completed_count}/{total_activities} activities completed ({progress*100:.1f}%)**")

        if progress == 1.0:
            st.success("🎉 Congratulations! You've completed all activities for today!")
            st.balloons()

    # Weekly summary
    st.subheader("📊 Weekly Summary")
    if st.button("📈 Generate Weekly Report"):
        weekly_summary = gpt_mini_query(f"Based on the user's activity tracking, provide a weekly progress summary and motivation. Completed activities: {completed_count}/{total_activities}", exercise_context)
        st.write(weekly_summary)

def chatbot_page():
    st.header("Chat with Your AI Coach")

    # Show user profile summary if data is available
    if st.session_state.user_data:
        with st.expander("📊 Your Profile Summary", expanded=False):
            data = st.session_state.user_data

            # Personal info
            if data.get('age') and data.get('age') != 'N/A':
                st.write(f"**Age:** {data['age']}")
            if data.get('gender') and data.get('gender') != 'N/A':
                st.write(f"**Gender:** {data['gender']}")
            if data.get('height') and data.get('height') != 'N/A':
                st.write(f"**Height:** {data['height']} cm")

            # Health metrics
            col1, col2 = st.columns(2)
            with col1:
                if data.get('weight') and data.get('weight') != 'N/A':
                    st.write(f"**Current Weight:** {data['weight']} kg")
                if data.get('target_weight') and data.get('target_weight') != 'N/A':
                    st.write(f"**Target Weight:** {data['target_weight']} kg")
                if data.get('bmi') and data.get('bmi') != 'N/A':
                    st.write(f"**BMI:** {data['bmi']}")

            with col2:
                if data.get('body_fat_percentage') and data.get('body_fat_percentage') != 'N/A':
                    st.write(f"**Body Fat:** {data['body_fat_percentage']}%")
                if data.get('skeletal_muscle_mass') and data.get('skeletal_muscle_mass') != 'N/A':
                    st.write(f"**Muscle Mass:** {data['skeletal_muscle_mass']} kg")
                if data.get('basal_metabolic_rate') and data.get('basal_metabolic_rate') != 'N/A':
                    st.write(f"**BMR:** {data['basal_metabolic_rate']} kcal")

            # Daily routine
            if data.get('food_routine'):
                st.write(f"**Food Routine:** {data['food_routine'][:100]}...")
            if data.get('exercise_routine'):
                st.write(f"**Exercise Routine:** {data['exercise_routine'][:100]}...")

    # Display chat history
    for msg in st.session_state.conversation:
        if msg['role'] == 'user':
            st.write(f"**You:** {msg['content']}")
        else:
            st.write(f"**Coach:** {msg['content']}")

    # Chat input
    user_input = st.text_input("Share your progress or ask questions:")

    if st.button("Send"):
        if user_input:
            st.session_state.conversation.append({"role": "user", "content": user_input})

            # Create comprehensive context
            context = create_chatbot_context()

            response = gpt_mini_query(user_input, context)

            st.session_state.conversation.append({"role": "assistant", "content": response})
            st.rerun()

def create_chatbot_context():
    """Create comprehensive context for the chatbot"""
    data = st.session_state.user_data
    context_parts = []

    # Personal information
    if data.get('age') and data.get('age') != 'N/A':
        context_parts.append(f"Age: {data['age']}")
    if data.get('gender') and data.get('gender') != 'N/A':
        context_parts.append(f"Gender: {data['gender']}")
    if data.get('height') and data.get('height') != 'N/A':
        context_parts.append(f"Height: {data['height']} cm")

    # Health metrics
    health_metrics = []
    if data.get('weight') and data.get('weight') != 'N/A':
        health_metrics.append(f"Current weight: {data['weight']} kg")
    if data.get('target_weight') and data.get('target_weight') != 'N/A':
        health_metrics.append(f"Target weight: {data['target_weight']} kg")
    if data.get('bmi') and data.get('bmi') != 'N/A':
        health_metrics.append(f"BMI: {data['bmi']}")
    if data.get('body_fat_percentage') and data.get('body_fat_percentage') != 'N/A':
        health_metrics.append(f"Body fat percentage: {data['body_fat_percentage']}%")
    if data.get('skeletal_muscle_mass') and data.get('skeletal_muscle_mass') != 'N/A':
        health_metrics.append(f"Skeletal muscle mass: {data['skeletal_muscle_mass']} kg")
    if data.get('basal_metabolic_rate') and data.get('basal_metabolic_rate') != 'N/A':
        health_metrics.append(f"Basal metabolic rate: {data['basal_metabolic_rate']} kcal")
    if data.get('visceral_fat_level') and data.get('visceral_fat_level') != 'N/A':
        health_metrics.append(f"Visceral fat level: {data['visceral_fat_level']}")

    if health_metrics:
        context_parts.append("Health Metrics: " + ", ".join(health_metrics))

    # Daily routines
    if data.get('food_routine'):
        context_parts.append(f"Daily Food Routine: {data['food_routine']}")
    if data.get('exercise_routine'):
        context_parts.append(f"Daily Exercise Routine: {data['exercise_routine']}")

    # Activity tracking
    if st.session_state.daily_tracker:
        completed_activities = [activity for activity, done in st.session_state.daily_tracker.items() if done]
        if completed_activities:
            context_parts.append(f"Today's completed activities: {', '.join(completed_activities)}")

    # Combine all context
    if context_parts:
        full_context = "User Profile: " + ". ".join(context_parts)
        return full_context
    else:
        return "General weight loss coaching context"
