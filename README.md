# Scentify

Perfume recommendation app.

## Setup

1. Install dependencies:
   pip install -r requirements.txt

2. Create .env file with your API key:
   FRAGELLA_API_KEY=your_key_here

3. Run the app:
   streamlit run scentify.py

4. Open http://localhost:8501 in your browser

## What it does

- Search: Find perfumes by name or brand
- Questionnaire: Answer questions to get perfume recommendations
- Inventory: Save your perfumes and get ML-based recommendations

## Files

- scentify.py: Main app
- api/fragella.py: Connects to perfume database
- ml/recommender.py: Machine learning recommendations
- ui/styles.py: App styling
- data/: Stores your saved perfumes and settings

## Authors

Jil, Diego, Luis, Livio, Micha

ChatGPT was used as an auxiliary resource for selected questions about the content and to debug the code.