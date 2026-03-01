# Smart Study Planner — Advanced (AI + NLP + Recommender)

This project extends the Smart Study Planner with:
- A machine learning model that predicts subject-level weakness probabilities.
- A simple rule-based NLP sentiment analyzer that reads short feedback and adjusts weakness scores.
- A content-based recommender that suggests learning resources per subject.

## Quick start
1. Create venv and activate it
   ```bash
   python -m venv venv
   venv\Scripts\activate   # Windows
   source venv/bin/activate  # mac/linux
   ```
2. Install dependencies
   ```bash
   pip install -r requirements.txt
   ```
3. Train the ML model
   ```bash
   python ml/train_model.py
   ```
   This creates `ml/model.pkl` which contains the trained model and feature names.
4. Run the app
   ```bash
   streamlit run app.py
   ```
5. Open the provided URL (usually http://localhost:8501)

## Notes
- NLP sentiment is rule-based (simple lexicon) to avoid heavy external dependencies.
- The recommender uses a small CSV of resource metadata in `assets/resources.csv` and matches by subject/tags.
