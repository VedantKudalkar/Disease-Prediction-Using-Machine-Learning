# 🩺 Disease Prediction System (Django)

A robust web-based application that predicts potential diseases based on user symptoms using Machine Learning (Random Forest, CatBoost, MLP). It also provides specialist recommendations and WHO health updates.

## ✨ Features

- **Symptom-Based Prediction**: Enter symptoms to get a list of potential diseases with confidence scores.
- **Hybrid Scoring System**: Combines ML model probability with exact symptom matching for higher accuracy.
- **Specialist Finder**: Suggests the type of doctor to visit and provides a Google Maps link to find one nearby.
- **WHO Updates**: Displays the latest pandemic and health alerts from the World Health Organization.
- **Symptom Autocomplete**: Helps users select valid symptoms from the dataset.

## 🛠️ Tech Stack

- **Backend**: Django (Python)
- **Machine Learning**: Scikit-learn, CatBoost, Pandas, NumPy
- **Frontend**: HTML, CSS, JavaScript
- **Data Storage**: CSV & Pickle files (Model persistence)

## 📂 Project Structure

```
Disease Prediction System/
├── disease_prediction/       # Main Django Project
│   ├── predictor/            # App containing logic (Views, Models)
│   │   ├── models/           # ML Models (.pkl files)
│   │   ├── data/             # Datasets (.csv files)
│   │   ├── views.py          # Prediction logic & API endpoints
│   ├── templates/            # HTML Templates
│   ├── static/               # CSS, JS, Images
│   ├── manage.py             # Django entry point
```

## 🚀 Installation & Setup

### 1. Clone the Repository
```bash
git clone <repository-url>
cd "Disease Prediction System (Django)/disease_prediction"
```

### 2. Create a Virtual Environment (Optional but Recommended)
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install django pandas numpy scikit-learn catboost
```

### 4. Run the Server
```bash
python manage.py runserver
```

Access the app at: `http://127.0.0.1:8000/`

## 🧠 How It Works

1. **Data Processing**: The system uses TF-IDF Vectorization to convert symptom text into numerical features.
2. **Model Ensemble**: A Voting Classifier combines Random Forest, CatBoost, and MLP Neural Network for robust predictions.
3. **Hybrid Logic**: The final score is a weighted average of the model's probability (70%) and the direct symptom overlap count (30%).

## 📂 File Explanations

### `disease prediction django.py`
This is the **Model Training & Testing Script**. It is responsible for:
1.  **Loading Data**: Reads `Original_Dataset.csv` containing disease-symptom mappings.
2.  **Preprocessing**: Cleans symptom names (removes underscores, lowercases) and converts them into a TF-IDF matrix.
3.  **Model Training**: Trains an **Ensemble Classifier** consisting of:
    *   **Random Forest**: Good for structured data and handling non-linear relationships.
    *   **CatBoost**: Optimized for categorical data and high accuracy.
    *   **MLP Classifier (Neural Network)**: Captures complex patterns in the data.
4.  **Hybrid Scoring**: Implements logic to combine the model's statistical prediction with a direct symptom keyword match to ensure relevance.
5.  **Console Testing**: Contains a `test_input()` function to interactively test predictions in the terminal.

### 🧠 Model Files (`.pkl`)
These files are serialized Python objects created by `disease prediction django.py` and used by the Django app for real-time predictions:

*   **`disease_model.pkl`**: The trained Voting Classifier (Ensemble model) that predicts the disease based on the TF-IDF vector of symptoms.
*   **`tfidf_vectorizer.pkl`**: The fitted TF-IDF Vectorizer used to convert user input (text) into the numerical format the model understands.
*   **`label_encoder.pkl`**: Decodes the model's numerical output (e.g., `15`) back into the actual disease name (e.g., `Malaria`).
*   **`id_to_disease.pkl`**: A dictionary mapping the numerical ID to the disease name (redundant but faster lookup).
*   **`disease_symptom_dict.pkl`**: A dictionary containing the set of valid symptoms for each disease. This is crucial for the **Hybrid Scoring** logic to calculate the "Symptom Match" percentage.

## 🔮 Future Improvements

- [ ] **User Accounts**: Save prediction history.
- [ ] **Database Integration**: Move from CSVs to SQLite/PostgreSQL.
- [ ] **Feedback Loop**: Allow users to correct predictions to retrain the model.
- [ ] **Enhanced UI**: Modernize the interface with TailwindCSS.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📜 License

This project is open-source and available under the MIT License.
