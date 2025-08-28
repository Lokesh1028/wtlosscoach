import base64
import io
from PIL import Image

def encode_image(image):
    """Encode PIL Image to base64"""
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode('utf-8')

def flatten_inbody_data(data):
    """Flatten nested InBody data structure to flat keys"""
    print(f"Input data type: {type(data)}")
    print(f"Input data keys: {list(data.keys()) if isinstance(data, dict) else 'Not a dict'}")
    
    flattened = {}
    
    # If data is already flat (has direct keys like 'age', 'gender'), return as-is
    if isinstance(data, dict) and 'age' in data and 'gender' in data:
        print("Data is already flat, returning as-is")
        return data

    # Extract personal info
    if 'personal_info' in data:
        flattened['age'] = data['personal_info'].get('age', 'N/A')
        flattened['gender'] = data['personal_info'].get('gender', 'N/A')
        flattened['height'] = data['personal_info'].get('height_cm', 'N/A')
    if 'body_composition_analysis' in data:
        bca = data['body_composition_analysis']
        flattened['total_body_water'] = bca.get('total_body_water', {}).get('value', 'N/A')
        flattened['protein'] = bca.get('protein', {}).get('value', 'N/A')
        flattened['minerals'] = bca.get('minerals', {}).get('value', 'N/A')
        flattened['body_fat_mass'] = bca.get('body_fat_mass', {}).get('value', 'N/A')
        flattened['weight'] = bca.get('weight', {}).get('value', 'N/A')
        
        # Try to extract BMR if available (might be in different sections)
        if 'basal_metabolic_rate' in bca:
            flattened['basal_metabolic_rate'] = bca['basal_metabolic_rate'].get('value', 'N/A')

    # Extract muscle fat analysis
    if 'muscle_fat_analysis' in data:
        mfa = data['muscle_fat_analysis']
        flattened['skeletal_muscle_mass'] = mfa.get('skeletal_muscle_mass', {}).get('value', 'N/A')

    # Extract obesity analysis
    if 'obesity_analysis' in data:
        oa = data['obesity_analysis']
        flattened['bmi'] = oa.get('bmi', {}).get('value', 'N/A')
        flattened['body_fat_percentage'] = oa.get('percent_body_fat', {}).get('value', 'N/A')

    # Extract health scores
    if 'health_scores' in data:
        hs = data['health_scores']
        flattened['inbody_score'] = hs.get('inbody_score', {}).get('value', 'N/A')
        flattened['visceral_fat_level'] = hs.get('visceral_fat_level', {}).get('value', 'N/A')
        
        # Check for BMR in health scores
        if 'basal_metabolic_rate' in hs:
            flattened['basal_metabolic_rate'] = hs['basal_metabolic_rate'].get('value', 'N/A')

    # Extract weight control targets
    if 'weight_control_targets' in data:
        wct = data['weight_control_targets']
        flattened['target_weight'] = wct.get('target_weight', {}).get('value', 'N/A')
        flattened['weight_control'] = wct.get('weight_control', {}).get('value', 'N/A')
        flattened['fat_control'] = wct.get('fat_control', {}).get('value', 'N/A')
        flattened['muscle_control'] = wct.get('muscle_control', {}).get('value', 'N/A')

    # Extract segmental lean analysis
    if 'segmental_lean_analysis_kg' in data:
        flattened['segmental_lean_analysis'] = data['segmental_lean_analysis_kg']

    # Extract body balance evaluation
    if 'body_balance_evaluation' in data:
        flattened['body_balance_evaluation'] = data['body_balance_evaluation']

    # Debug: Print what we extracted
    print(f"Flattened data keys: {list(flattened.keys())}")
    print(f"Sample values: age={flattened.get('age')}, gender={flattened.get('gender')}, weight={flattened.get('weight')}")
    
    # Check if essential keys are present
    essential_keys = ['age', 'gender', 'weight', 'bmi', 'body_fat_percentage']
    missing_keys = [key for key in essential_keys if key not in flattened or flattened[key] == 'N/A']
    if missing_keys:
        print(f"WARNING: Missing essential keys: {missing_keys}")

    return flattened
