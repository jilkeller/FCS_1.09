# ML Recommender
import numpy as np
import pickle
import os
import random
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.preprocessing import StandardScaler
from collections import Counter


# Extract numerical features from perfume data
def extract_perfume_features(perfume):
    features = []
    
    all_accords = [
        'floral', 'fresh', 'woody', 'citrus', 'oriental', 'spicy', 
        'sweet', 'gourmand', 'fruity', 'aromatic', 'green', 'aquatic',
        'leather', 'powdery', 'herbal', 'amber', 'musk', 'vanilla',
        'rose', 'jasmine', 'lavender', 'bergamot', 'sandalwood', 'patchouli',
        'oud', 'vetiver', 'tobacco', 'animalic', 'earthy', 'smoky'
    ]
    
    # Convert to lowercase
    perfume_accords = perfume.get('main_accords', [])
    perfume_accords_lower = []
    for accord in perfume_accords:
        if isinstance(accord, str):
            perfume_accords_lower.append(accord.lower())
        else:
            perfume_accords_lower.append('')
    

    for accord in all_accords:
        has_accord = False
        for pa in perfume_accords_lower:
            if accord in pa:
                has_accord = True
                break
        if has_accord:
            features.append(1.0)
        else:
            features.append(0.0)
    
    # Seasonality features (normalized 0-1)
    seasonality = perfume.get('seasonality', {})
    features.append(float(seasonality.get('Winter', 3)) / 5.0)
    features.append(float(seasonality.get('Fall', 3)) / 5.0)
    features.append(float(seasonality.get('Spring', 3)) / 5.0)
    features.append(float(seasonality.get('Summer', 3)) / 5.0)
    
    # Occasion features (normalized 0-1)
    occasion = perfume.get('occasion', {})
    features.append(float(occasion.get('Day', 3)) / 5.0)
    features.append(float(occasion.get('Night', 3)) / 5.0)
    
    # Longevity score
    longevity_map = {
        'very weak': 0.1, 'weak': 0.3, 'moderate': 0.5, 'long lasting': 0.7,
        'long-lasting': 0.7, 'eternal': 0.9, 'very long lasting': 0.9
    }
    longevity_str = str(perfume.get('longevity', 'moderate')).lower()
    longevity_score = longevity_map.get(longevity_str, 0.5)
    features.append(longevity_score)
    
    # Sillage score
    sillage_map = {
        'intimate': 0.2, 'weak': 0.3, 'moderate': 0.5, 'strong': 0.7, 'enormous': 0.9
    }
    sillage_str = str(perfume.get('sillage', 'moderate')).lower()
    sillage_score = sillage_map.get(sillage_str, 0.5)
    features.append(sillage_score)
    
    # Gender encoding
    gender_map = {'Male': 0.0, 'Unisex': 0.5, 'Female': 1.0}
    gender = perfume.get('gender', 'Unisex')
    features.append(gender_map.get(gender, 0.5))
    
    return np.array(features)


# Build training dataset from user inventory
def build_training_dataset(user_inventory, all_perfumes, ml_config):
    X_positive = []
    X_negative = []
    
    # Get IDs of owned perfumes
    owned_ids = set()
    for p in user_inventory:
        owned_ids.add(p['id'])
    
    # Extract features from positive samples (owned perfumes)
    for perfume in user_inventory:
        features = extract_perfume_features(perfume)
        X_positive.append(features)
    
    # Get all non-owned perfumes
    non_owned = []
    for p in all_perfumes:
        if p['id'] not in owned_ids:
            non_owned.append(p)
    
    # Sample negative examples
    num_negatives = len(user_inventory) * ml_config['negative_samples_ratio']
    if len(non_owned) > num_negatives:
        negative_samples = random.sample(non_owned, int(num_negatives))
    else:
        negative_samples = non_owned
    
    # Extract features from negative samples
    for perfume in negative_samples:
        features = extract_perfume_features(perfume)
        X_negative.append(features)
    
    # Combine positive and negative samples
    X = np.array(X_positive + X_negative)
    y = np.array([1] * len(X_positive) + [0] * len(X_negative))
    
    return X, y


# Train ML model based on user's perfume collection
def train_ml_model(user_inventory, all_perfumes, ml_config, model_file, scaler_file):
    # Check if user has enough perfumes
    if len(user_inventory) < ml_config['min_inventory_size']:
        return None
    
    try:
        # Build training dataset
        X, y = build_training_dataset(user_inventory, all_perfumes, ml_config)
        
        if len(X) == 0:
            return None
        
        # Standardize features
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        # Train model based on configuration
        if ml_config['model_type'] == 'decision_tree':
            model = DecisionTreeClassifier(
                max_depth=5,
                min_samples_split=2,
                min_samples_leaf=1,
                random_state=ml_config['random_state']
            )
        else:
            # Default to logistic regression
            model = LogisticRegression(
                max_iter=1000,
                random_state=ml_config['random_state'],
                solver='lbfgs'
            )
        
        # Fit the model
        model.fit(X_scaled, y)
        
        # Get feature importance
        if hasattr(model, 'feature_importances_'):
            feature_importance = model.feature_importances_
        elif hasattr(model, 'coef_'):
            feature_importance = np.abs(model.coef_[0])
        else:
            feature_importance = None
        
        # Save model and scaler
        os.makedirs('data', exist_ok=True)
        with open(model_file, 'wb') as f:
            pickle.dump(model, f)
        with open(scaler_file, 'wb') as f:
            pickle.dump(scaler, f)
        
        return model, scaler, feature_importance
    
    except Exception as e:
        print("Error training ML model: " + str(e))
        return None


# Load previously trained ML model and scaler
def load_ml_model(model_file, scaler_file):
    try:
        if os.path.exists(model_file) and os.path.exists(scaler_file):
            with open(model_file, 'rb') as f:
                model = pickle.load(f)
            with open(scaler_file, 'rb') as f:
                scaler = pickle.load(f)
            return model, scaler
        return None
    except Exception as e:
        print("Error loading ML model: " + str(e))
        return None


# Get ML recommendations based on user's perfume collection
def get_ml_recommendations(user_inventory, all_perfumes, ml_config, model_file, scaler_file, top_n=10, ensure_diversity=True):
    # Check if user has enough perfumes
    if len(user_inventory) < ml_config['min_inventory_size']:
        return []
    
    # Train or load model
    model_data = train_ml_model(user_inventory, all_perfumes, ml_config, model_file, scaler_file)
    if not model_data:
        # Try loading existing model
        model_data = load_ml_model(model_file, scaler_file)
        if not model_data:
            return []
    
    model = model_data[0]
    scaler = model_data[1]
    
    # Get IDs of owned perfumes
    owned_ids = set()
    for p in user_inventory:
        owned_ids.add(p['id'])
    
    # Get candidate perfumes (non-owned)
    candidates = []
    for p in all_perfumes:
        if p['id'] not in owned_ids:
            candidates.append(p)
    
    if not candidates:
        return []
    
    # Score each candidate
    scored_perfumes = []
    for perfume in candidates:
        try:
            # Extract features
            features = extract_perfume_features(perfume)
            features_scaled = scaler.transform(features.reshape(1, -1))
            
            # Get prediction probability
            if hasattr(model, 'predict_proba'):
                prob = model.predict_proba(features_scaled)[0][1]
            else:
                prob = float(model.predict(features_scaled)[0])
            
            # Only include if above threshold
            if prob >= ml_config['min_recommendation_probability']:
                perfume_copy = perfume.copy()
                perfume_copy['ml_score'] = prob
                perfume_copy['ml_explanation'] = generate_ml_explanation(perfume, user_inventory, prob)
                scored_perfumes.append(perfume_copy)
        
        except Exception as e:
            print("Error scoring perfume " + perfume.get('name', 'Unknown') + ": " + str(e))
            continue
    
    # Sort by probability score (highest first)
    temp_list = []
    for i in range(len(scored_perfumes)):
        p = scored_perfumes[i]
        temp_list.append((p['ml_score'], i, p))
    temp_list.sort(reverse=True)
    scored_perfumes = []
    for score, i, p in temp_list:
        scored_perfumes.append(p)
    
    # Apply diversity filter if requested
    if ensure_diversity and len(scored_perfumes) > top_n:
        scored_perfumes = apply_diversity_filter(scored_perfumes, top_n)
    
    # Return top N results
    result = []
    for i in range(min(top_n, len(scored_perfumes))):
        result.append(scored_perfumes[i])
    return result


# Apply diversity filter to ensure variety in recommendations
def apply_diversity_filter(perfumes, top_n):
    if not perfumes:
        return []
    
    selected = []
    scent_type_counts = {}
    
    # Try to balance scent types
    for perfume in perfumes:
        if len(selected) >= top_n:
            break
        
        scent_type = perfume.get('scent_type', 'Fresh')
        current_count = scent_type_counts.get(scent_type, 0)
        
        # Allow if this scent type is underrepresented
        max_per_type = max(2, top_n // 5)
        if current_count < max_per_type or len(selected) < top_n // 2:
            selected.append(perfume)
            scent_type_counts[scent_type] = current_count + 1
    
    # Fill remaining slots if needed
    if len(selected) < top_n:
        for p in perfumes:
            if p not in selected:
                selected.append(p)
                if len(selected) >= top_n:
                    break
    
    return selected


# Generate human-readable explanation for recommendation
def generate_ml_explanation(perfume, user_inventory, score):
    # Analyze user preferences from inventory
    all_user_accords = []
    for inv_perfume in user_inventory:
        accords = inv_perfume.get('main_accords', [])
        for accord in accords:
            all_user_accords.append(accord)
    
    # Get most common accords in user's collection
    accord_counter = Counter()
    for a in all_user_accords:
        if isinstance(a, str):
            accord_counter[a.lower()] += 1
    
    top_user_accords = []
    for accord, count in accord_counter.most_common(3):
        top_user_accords.append(accord)
    
    # Find matching accords in recommended perfume
    perfume_accords = []
    for a in perfume.get('main_accords', []):
        if isinstance(a, str):
            perfume_accords.append(a.lower())
    
    matching_accords = []
    for a in perfume_accords:
        if a in top_user_accords:
            matching_accords.append(a)
    
    # Build explanation
    if matching_accords:
        accord_text = ", ".join(matching_accords[:2])
        explanation = "Matches your preference for " + accord_text + " scents"
    else:
        if perfume_accords:
            explanation = "Complements your collection with " + perfume_accords[0] + " notes"
        else:
            explanation = "Complements your collection with unique notes"
    
    # Add confidence level
    if score >= 0.8:
        confidence = "Highly recommended"
    elif score >= 0.7:
        confidence = "Strong match"
    else:
        confidence = "Good match"
    
    return confidence + " - " + explanation + " (" + str(int(score * 100)) + "% match)"


# Get model insights
def get_model_insights(user_inventory, ml_config):
    insights = {
        'inventory_size': len(user_inventory),
        'can_train_model': len(user_inventory) >= ml_config['min_inventory_size'],
        'model_type': ml_config['model_type'],
        'top_preferences': [],
        'diversity_score': 0.0
    }
    
    if not user_inventory:
        return insights
    
    # Analyze user preferences
    all_accords = []
    scent_types = []
    for perfume in user_inventory:
        accords = perfume.get('main_accords', [])
        for accord in accords:
            all_accords.append(accord)
        scent_types.append(perfume.get('scent_type', 'Fresh'))
    
    # Top preferences
    accord_counter = Counter()
    for a in all_accords:
        if isinstance(a, str):
            accord_counter[a.lower()] += 1
    
    for accord, count in accord_counter.most_common(5):
        insights['top_preferences'].append({
            'name': accord.title(),
            'count': count
        })
    
    # Diversity score (unique scent types / total)
    if scent_types:
        unique_types = set(scent_types)
        insights['diversity_score'] = len(unique_types) / len(scent_types)
    
    return insights
