---
title: Hinglish Expense Tracker
emoji: 💸
colorFrom: green
colorTo: blue
sdk: streamlit
sdk_version: 1.67.0
app_file: app.py
pinned: false
---
# Hinglish Expense Tracker

A small expense tracker that understands Hinglish descriptions. Type or speak what you bought (for example, "Swiggy se biryani mangwayi 350 ki"), and the app predicts the category, saves the expense, and warns you when you are close to or over your daily or monthly budget.

## Features

- **Category prediction:** A TF-IDF (character n-grams) and Logistic Regression model classifies expenses into food, transport, bills, or shopping.
- **Voice input:** Speak your expense using the microphone button, powered by the browser's speech recognition.
- **Expense management:** Add, edit, and delete expenses in an editable table.
- **Day-wise and month-wise budgets:** Set a budget for any specific day or month, with a default budget for everything else.
- **Budget alerts:** Warnings at 80% of the budget and when the budget is exceeded.
- **Insights:** Category-wise spending for any month, with a bar chart and a summary.

## Tech Stack

- Python, pandas, scikit-learn, joblib
- Streamlit (web app)
- streamlit-mic-recorder (voice input)

## Model Performance

| Experiment | Cross-validation mean accuracy |
|---|---|
| Word n-grams (1, 2) | 0.793 |
| Character n-grams `char_wb` (2, 5) | **0.829** |

The final model uses character n-grams, which handle spelling variations common in Hinglish (for example, "mangwaya" and "mangwayi"). On the held-out test set, the model reached an accuracy of 0.88.

## Project Structure

```
hinglish-expense-tracker/
â”œâ”€â”€ app.py              # Streamlit app (UI)
â”œâ”€â”€ predict.py          # predict_category() and text preprocessing
â”œâ”€â”€ tracker.py          # Expense and budget logic
â”œâ”€â”€ train_model.py      # Training, evaluation, and model export
â”œâ”€â”€ data/
â”‚   â””â”€â”€ expenses.csv    # Labeled Hinglish training data
â”œâ”€â”€ model/
â”‚   â””â”€â”€ expense_model.pkl
â””â”€â”€ requirements.txt
```

Personal expense and budget files (`data/user_expenses.csv`, `data/budgets.json`) are created at runtime and are excluded from version control.

## Setup

**1. Clone the repository**

```bash
git clone https://github.com/<anupriya7363-pixel>/Hinglish-expense-tracker.git
cd Hinglish-expense-tracker
```

**2. Create and activate a virtual environment**

Windows (PowerShell):
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

macOS / Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Train the model** (optional, a trained model is included)

```bash
python train_model.py
```

**5. Run the app**

```bash
streamlit run app.py
```

Then open http://localhost:8501 in your browser. Voice input works best in Chrome or Edge, on localhost.

## How It Works

1. The user enters a description in Hinglish, by typing or speaking.
2. The text is cleaned (lowercased, numbers replaced with a `num` token, punctuation removed).
3. The trained pipeline (TF-IDF + Logistic Regression) predicts the category.
4. The expense is saved to a CSV file, and totals are compared against the day and month budgets.

## Screenshots

| Add expense | Budgets | Insights |
|---|---|---|
| ![Add expense](docs/add-expense.jpg) | ![Budgets](docs/budgets.jpg) | ![Insights](docs/insights.jpg) |<!-- Add screenshots here -->


## Future Improvements

- Auto-extract the amount from the description
- Learn from user corrections to retrain the model
- Per-user accounts and data separation
- Smarter spending suggestions

## License

MIT

