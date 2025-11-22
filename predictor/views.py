import os
import csv
import json
import pickle
import numpy as np
import pandas as pd
from urllib.parse import unquote
from django.conf import settings
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from urllib.parse import quote_plus

# ✅ Base path to your assets
MODEL_PATH = os.path.join(settings.BASE_DIR, 'predictor')

# ✅ Load ML model components
with open(os.path.join(MODEL_PATH, 'disease_model.pkl'), 'rb') as f:
    model = pickle.load(f)

with open(os.path.join(MODEL_PATH, 'tfidf_vectorizer.pkl'), 'rb') as f:
    tfidf = pickle.load(f)

with open(os.path.join(MODEL_PATH, 'label_encoder.pkl'), 'rb') as f:
    le = pickle.load(f)

with open(os.path.join(MODEL_PATH, 'id_to_disease.pkl'), 'rb') as f:
    id_to_disease = pickle.load(f)

with open(os.path.join(MODEL_PATH, 'disease_symptom_dict.pkl'), 'rb') as f:
    disease_symptom_dict = pickle.load(f)

# ✅ Load CSV-based metadata
doc_data = pd.read_csv(os.path.join(MODEL_PATH, 'Doctor_Versus_Disease.csv'), encoding='latin1', names=["Disease", "Specialist"])
des_data = pd.read_csv(os.path.join(MODEL_PATH, 'Disease_Description.csv'))

# ✅ Load symptom list from CSV: PLACE YOUR symptoms.csv FILE HERE
SYMPTOM_FILE = os.path.join(MODEL_PATH, "symptoms.csv")

try:
    with open(SYMPTOM_FILE, "r") as f:
        ALL_SYMPTOMS = [row[0].strip().lower() for row in csv.reader(f) if row]
except Exception as e:
    print(f"[ERROR] Failed to load symptoms.csv: {e}")
    ALL_SYMPTOMS = []


# 🔍 Auto-suggest symptoms based on prefix matching
def suggest(request):
    try:
        query = unquote(request.GET.get('q', '')).lower().strip()
        if not query:
            return JsonResponse([], safe=False)

        # Only return symptoms that start with the query
        matches = [symptom for symptom in ALL_SYMPTOMS if symptom.startswith(query)]
        return JsonResponse(matches[:10], safe=False)
    except Exception as e:
        print(f"[ERROR] Autocomplete failed: {e}")
        return JsonResponse([], safe=False)


# 🌍 WHO Updates (static content)
def who_updates(request=None):
    updates = [
        {
            "name": "COVID-19 Pandemic",
            "image": "covid19.png",
            "description": "Global pandemic caused by the SARS-CoV-2 virus, affecting respiratory health.",
            "link": "https://www.who.int/health-topics/coronavirus"
        },
        {
            "name": "Spanish Flu (1918 Influenza Pandemic)",
            "image": "spanish_flu.png",
            "description": "Severe influenza pandemic of 1918 caused by the H1N1 influenza virus.",
            "link": "https://en.wikipedia.org/wiki/Spanish_flu"
        },
        {
            "name": "HIV/AIDS Pandemic",
            "image": "hiv_aids.png",
            "description": "Global pandemic caused by the Human Immunodeficiency Virus (HIV).",
            "link": "https://www.who.int/health-topics/hiv-aids"
        },
        {
            "name": "Swine Flu (H1N1 Pandemic 2009)",
            "image": "swine_flu.png",
            "description": "Pandemic caused by a novel strain of the H1N1 influenza virus.",
            "link": "https://en.wikipedia.org/wiki/2009_flu_pandemic"
        }
    ]
    return JsonResponse(updates, safe=False)


# 🧠 Predict Disease
@csrf_exempt
def predict(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Invalid request method'}, status=400)

    try:
        data = json.loads(request.body.decode('utf-8'))
        symptoms = [s.strip().lower() for s in data.get('symptoms', [])]

        if not symptoms:
            return JsonResponse({'error': 'No symptoms provided.'}, status=400)

        input_text = ' '.join(symptoms)
        input_vec = tfidf.transform([input_text])
        probs = model.predict_proba(input_vec)[0]
        top_indices = np.argsort(probs)[::-1]
        input_symptom_set = set(symptoms)

        hybrid_scores = []

        for idx in top_indices:
            disease = id_to_disease[idx]
            prob = probs[idx]
            disease_symptoms = disease_symptom_dict.get(disease, set())

            overlap = len(input_symptom_set.intersection(disease_symptoms))
            if overlap == 0:
                continue

            match_score = overlap / len(input_symptom_set) if input_symptom_set else 0
            hybrid_score = (prob * 0.7) + (match_score * 0.3)

            specialist = doc_data[doc_data['Disease'] == disease]['Specialist'].values
            description = des_data[des_data['Disease'] == disease]['Description'].values

            hybrid_scores.append({
                "disease": disease,
                "confidence": float(round(prob * 100, 2)),
                "match": float(round(match_score * 100, 2)),
                "hybrid": float(round(hybrid_score * 100, 2)),
                "specialist": specialist[0] if len(specialist) else "Not available",
                "description": description[0] if len(description) else "Not available"
            })

        hybrid_scores = sorted(hybrid_scores, key=lambda x: x["hybrid"], reverse=True)

        if not hybrid_scores:
            print(f"[DEBUG] No match found for symptoms: {symptoms}")
            return JsonResponse({
                "results": [],
                "error": "No matching diseases found. Try refining your symptoms."
            })

        print(f"[DEBUG] Top 3 results for symptoms {symptoms}: {hybrid_scores[:3]}")
        return JsonResponse({"results": hybrid_scores[:3]})

    except Exception as e:
        print(f"[ERROR] Prediction failed: {e}")
        return JsonResponse({'error': 'Could not process request. Please try again.'}, status=500)


# 👨‍⚕️ Find Specialist
@csrf_exempt
def get_specialist(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Invalid request method'}, status=400)

    try:
        data = json.loads(request.body.decode('utf-8'))
        disease = data.get('disease', '').strip()
        location = data.get('location', '').strip()

        if not disease or not location:
            return JsonResponse({'error': 'Missing disease or location'}, status=400)

        specialist_row = doc_data[doc_data['Disease'].str.lower() == disease.lower()]
        specialist = specialist_row['Specialist'].values[0] if not specialist_row.empty else "Doctor"

        search_query = f"{specialist} near {location}"
        maps_url = f"https://www.google.com/maps/search/{quote_plus(search_query)}"

        return JsonResponse({
            'specialist': specialist,
            'maps_link': maps_url
        })

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)



# 🏠 Render Home Page
def home(request):
    return render(request, 'home.html')
