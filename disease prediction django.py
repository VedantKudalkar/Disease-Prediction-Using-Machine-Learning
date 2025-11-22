# ✅ Imports
import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from catboost import CatBoostClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
import warnings
warnings.filterwarnings("ignore")

# ✅ Load your files
s_data = pd.read_csv("/content/Original_Dataset.csv") 
doc_data = pd.read_csv("/content/Doctor_Versus_Disease.csv", encoding='latin1', names=["Disease", "Specialist"])
des_data = pd.read_csv("/content/Disease_Description.csv")

# ✅ Clean symptom names
def clean_symptoms(df):
    for col in df.columns[1:]:
        df[col] = df[col].str.replace('_', ' ').str.lower().fillna("unknown")
    return df

s_data = clean_symptoms(s_data)
s_data = s_data.drop_duplicates()

# ✅ Store all symptoms per disease as a set (for exact phrase matching)
disease_symptom_dict = {}
for _, row in s_data.iterrows():
    disease = row["Disease"]
    symptoms = set([str(sym).strip().lower() for sym in row[1:-1] if sym and sym != 'unknown'])
    if disease not in disease_symptom_dict:
        disease_symptom_dict[disease] = symptoms

# ✅ Create TF-IDF symptom text for modeling
def make_symptom_sentence(row):
    return ' '.join([str(s).strip().lower() for s in row[1:-1] if s and s != 'unknown'])

s_data['symptom_text'] = s_data.apply(make_symptom_sentence, axis=1)

# ✅ Label encode diseases
le = LabelEncoder()
s_data["EncodedDisease"] = le.fit_transform(s_data["Disease"])

# ✅ TF-IDF Vectorization
tfidf = TfidfVectorizer()
X_tfidf = tfidf.fit_transform(s_data["symptom_text"])
y = s_data["EncodedDisease"]

# ✅ Build and train ensemble model
ensemble = VotingClassifier(estimators=[
    ("rf", RandomForestClassifier()),
    ("cb", CatBoostClassifier(verbose=0)),
    ("mlp", MLPClassifier(hidden_layer_sizes=(100, 50), max_iter=300, random_state=42))
], voting='soft')

ensemble.fit(X_tfidf, y)

# ✅ Reverse mapping
id_to_disease = dict(zip(s_data["EncodedDisease"], s_data["Disease"]))

# ✅ Prediction System
def test_input():
    print("\n🩺 Welcome to the Symptom Checker!")
    try:
        while True:
            try:
                n = int(input("How many symptoms do you want to enter? "))
                if n <= 0:
                    print("❌ Enter a positive number.")
                    continue
                break
            except ValueError:
                print("❌ Invalid number. Try again.")

        # 🧾 Input
        symptoms = []
        for i in range(n):
            s = input(f"Enter symptom {i+1}: ").strip().lower().replace('_', ' ')
            if s:
                symptoms.append(s)

        input_text = ' '.join(symptoms)
        input_vec = tfidf.transform([input_text])

        # 🔮 Model prediction
        probs = ensemble.predict_proba(input_vec)[0]
        top_indices = np.argsort(probs)[::-1]
        predictions = [(idx, probs[idx]) for idx in top_indices]

        # 🧠 Hybrid scoring with exact phrase-level matching
        input_symptoms_set = set(symptoms)
        hybrid_scores = []

        for idx, prob in predictions:
            disease = id_to_disease[idx]
            disease_symptoms = disease_symptom_dict.get(disease, set())

            overlap = len(input_symptoms_set.intersection(disease_symptoms))
            if overlap == 0:
                continue  # ❌ Skip diseases with no matching symptom phrases

            match_score = overlap / len(input_symptoms_set) if input_symptoms_set else 0
            hybrid_score = (prob * 0.7) + (match_score * 0.3)
            hybrid_scores.append((disease, hybrid_score, prob, match_score))

        if not hybrid_scores:
            print("\n❌ No matching disease found with relevant symptoms.")
            return

        # ✅ Sort by hybrid score and show top up to 3
        hybrid_scores.sort(key=lambda x: x[1], reverse=True)
        print("\n### 🦾 Top Predicted Diseases (Hybrid Scoring) ###")
        for i, (disease, hybrid, prob, match) in enumerate(hybrid_scores[:3]):
            specialist = doc_data[doc_data['Disease'] == disease]['Specialist'].values
            description = des_data[des_data['Disease'] == disease]['Description'].values
            print(f"\n{i+1}. 🩺 Disease: {disease}")
            print(f"   🤖 Model Confidence: {prob*100:.2f}%")
            print(f"   🧩 Symptom Match: {match*100:.2f}%")
            print(f"   🧠 Hybrid Score: {hybrid*100:.2f}%")
            print(f"   👨‍⚕️ Specialist: {specialist[0] if len(specialist) else 'Not available'}")
            print(f"   📝 Description: {description[0] if len(description) else 'Not available'}")

        again = input("\nWould you like to check another set of symptoms? (yes/no): ").strip().lower()
        if again == "yes":
            test_input()
        else:
            print("\n🙏 Thank you for using the Symptom Checker!")

    except Exception as e:
        print("❌ Error:", e)

# ✅ Start it
test_input()
