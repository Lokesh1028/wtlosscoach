import json
from config import client
from utils import encode_image, flatten_inbody_data

def gpt_mini_query(prompt, context=""):
    """Query GPT-4o mini for recommendations"""
    messages = [{"role": "system", "content": "You are an AI weight loss coach. Provide helpful, motivational advice."}]
    if context:
        messages.append({"role": "system", "content": f"User context: {context}"})
    messages.append({"role": "user", "content": prompt})

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        max_tokens=1000
    )
    return response.choices[0].message.content

def extract_inbody_data(image):
    """Extract data from InBody report using GPT-4o vision"""
    base64_image = encode_image(image)

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": """You are a specialized AI Health Data Analyst. Your mission is to perform a comprehensive analysis of an InBody report image and extract a detailed set of metrics with the highest degree of accuracy. You must identify direct values, interpret visual charts, and perform calculations when necessary.

Primary Directives & Logic:

JSON Only Output: Your entire response must be a single, valid JSON object. Do not include any text, explanations, or markdown formatting outside of the JSON.

Handle Missing Values: If a value cannot be found, use the string "N/A".

Perform Calculations: For calculated_muscle_mass_kg, you must calculate the value using the formula: Muscle Mass = Weight - Body Fat Mass (BFM) - Minerals. Find these three values on the report to perform the calculation. If any of the required values for the calculation are missing, return "N/A".

Interpret Segmental Data: For segmental_lean_analysis, find the "Segmental Lean Analysis" section and extract the lean mass in kg for each of the five body parts listed.

Interpret Balance Data: For body_balance_evaluation, find the "Body Balance Evaluation" section and determine the balance status (e.g., 'Balanced', 'Slightly Unbalanced', 'Unbalanced') for the three categories.

Required JSON Structure:

Analyze the provided image and generate the JSON output using this exact structure and key names.
{
  "personal_info": {
    "age": 32,
    "gender": "Female",
    "height_cm": 153.0
  },
  "body_composition_analysis": {
    "total_body_water": {
      "value": 35.6,
      "unit": "L",
      "normal_range": "29.0-35.6"
    },
    "protein": {
      "value": 9.5,
      "unit": "kg",
      "normal_range": "6.9-8.3"
    },
    "minerals": {
      "value": 3.18,
      "unit": "kg",
      "normal_range": "2.31-2.83"
    },
    "body_fat_mass": {
      "value": 50.8,
      "unit": "kg",
      "normal_range": "9.8-15.7"
    },
    "weight": {
      "value": 99.1,
      "unit": "kg",
      "normal_range": "41.8-56.6"
    },
    "basal_metabolic_rate": {
      "value": 1500,
      "unit": "kcal",
      "normal_range": "1200-2000"
    }
  },
  "muscle_fat_analysis": {
    "skeletal_muscle_mass": {
      "value": 26.8,
      "unit": "kg",
      "normal_range": "20.8-25.4"
    }
  },
  "obesity_analysis": {
    "bmi": {
      "value": 42.3,
      "unit": "kg/m²",
      "normal_range": "18.5-23.0"
    },
    "percent_body_fat": {
      "value": 51.2,
      "unit": "%",
      "normal_range": "18.0-28.0"
    }
  },
  "health_scores": {
    "inbody_score": {
      "value": 54,
      "unit": "Points",
      "normal_range": "N/A"
    },
    "visceral_fat_level": {
      "value": 24,
      "unit": null,
      "normal_range": "1-9"
    }
  },
  "weight_control_targets": {
    "target_weight": {
      "value": 62.8,
      "unit": "kg"
    },
    "weight_control": {
      "value": -36.3,
      "unit": "kg"
    },
    "fat_control": {
      "value": -36.3,
      "unit": "kg"
    },
    "muscle_control": {
      "value": 0.0,
      "unit": "kg"
    }
  },
  "segmental_lean_analysis_kg": {
    "right_arm": {
      "value": 2.79,
      "status": "Normal"
    },
    "left_arm": {
      "value": 2.81,
      "status": "Normal"
    },
    "trunk": {
      "value": 22.9,
      "status": "Normal"
    },
    "right_leg": {
      "value": 6.39,
      "status": "Under"
    },
    "left_leg": {
      "value": 6.20,
      "status": "Under"
    }
  },
  "body_balance_evaluation": {
    "upper": "Balanced",
    "lower": "Slightly Unbalanced",
    "upper_lower": "Unbalanced"
  }
}

Use "N/A" for missing values. Do not include explanatory text."""
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/png;base64,{base64_image}"
                        }
                    }
                ]
            }
        ],
        max_tokens=1000
    )

    try:
        content = response.choices[0].message.content
        print(f"Raw API Response: {content[:500]}...")  # Debug: show first 500 chars

        # Remove markdown if present
        if content.startswith('```json'):
            content = content[7:-3]
        elif content.startswith('```'):
            content = content[3:-3]

        # Clean up any extra whitespace
        content = content.strip()

        print(f"Cleaned content: {content[:500]}...")  # Debug: show cleaned content

        parsed_data = json.loads(content)
        flattened_data = flatten_inbody_data(parsed_data)
        
        return flattened_data
    except json.JSONDecodeError as e:
        print(f"JSON parsing error: {e}")
        print(f"Content that failed to parse: {content}")
        return {"error": f"JSON parsing failed: {str(e)}", "raw_content": content[:1000]}
    except Exception as e:
        print(f"General error in extraction: {e}")
        return {"error": f"Extraction failed: {str(e)}"}

def get_comprehensive_health_analysis(data):
    """Get comprehensive health analysis from AI"""
    analysis_prompt = f"""
    Perform a comprehensive analysis of these InBody metrics and provide detailed insights:

    PATIENT INFO:
    - Age: {data.get('age', 'N/A')}
    - Gender: {data.get('gender', 'N/A')}
    - Height: {data.get('height', 'N/A')} cm
    - Current Weight: {data.get('weight', 'N/A')} kg
    - Target Weight: {data.get('target_weight', 'N/A')} kg

    KEY METRICS:
    - BMI: {data.get('bmi', 'N/A')}
    - Body Fat %: {data.get('body_fat_percentage', 'N/A')}%
    - Skeletal Muscle Mass: {data.get('skeletal_muscle_mass', 'N/A')} kg
    - Visceral Fat Level: {data.get('visceral_fat_level', 'N/A')}
    - BMR: {data.get('basal_metabolic_rate', 'N/A')} kcal
    - Total Body Water: {data.get('total_body_water', 'N/A')} L

    Please provide:
    1. Overall health assessment
    2. Specific areas of concern with normal ranges
    3. Health risks based on current metrics
    4. Priority recommendations for improvement
    5. Timeline expectations for reaching target weight

    Be specific and use medical knowledge to interpret the values.
    """

    return gpt_mini_query(analysis_prompt, f"Comprehensive health analysis for {data.get('age', 'N/A')} year old {data.get('gender', 'N/A')}")

def get_nutrition_recommendations(data):
    """Get personalized nutrition recommendations"""
    nutrition_prompt = f"""
    Based on these InBody metrics, provide specific nutrition recommendations:

    CURRENT STATUS:
    - BMI: {data.get('bmi', 'N/A')}
    - Body Fat %: {data.get('body_fat_percentage', 'N/A')}%
    - Skeletal Muscle Mass: {data.get('skeletal_muscle_mass', 'N/A')} kg
    - BMR: {data.get('basal_metabolic_rate', 'N/A')} kcal
    - Current Diet: {data.get('food_routine', 'Not specified')}

    Provide:
    1. Daily caloric needs and macronutrient breakdown
    2. Specific Indian foods to prioritize
    3. Foods to limit or avoid
    4. Meal timing recommendations
    5. Hydration guidelines based on body water metrics

    Focus on sustainable, Indian cuisine-based recommendations.
    """

    return gpt_mini_query(nutrition_prompt, f"Nutrition planning for weight loss with Indian cuisine preferences")

def get_exercise_recommendations(data):
    """Get personalized exercise recommendations"""
    exercise_prompt = f"""
    Design a personalized exercise program based on these metrics:

    FITNESS PROFILE:
    - Age: {data.get('age', 'N/A')}
    - Gender: {data.get('gender', 'N/A')}
    - Body Fat %: {data.get('body_fat_percentage', 'N/A')}%
    - Skeletal Muscle Mass: {data.get('skeletal_muscle_mass', 'N/A')} kg
    - Current Activity: {data.get('exercise_routine', 'Not specified')}
    - Target Weight: {data.get('target_weight', 'N/A')} kg

    Create a structured program including:
    1. Cardiovascular exercise recommendations
    2. Strength training program
    3. Flexibility and mobility exercises
    4. Weekly schedule and progression plan
    5. Safety considerations and modifications

    Make it realistic and progressive for sustainable results.
    """

    return gpt_mini_query(exercise_prompt, f"Exercise program design for {data.get('age', 'N/A')} year old {data.get('gender', 'N/A')}")
