from flask import Flask, request, render_template, jsonify
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from thefuzz import fuzz

app = Flask(__name__)

# -------------------------
# Google Sheets Setup
# -------------------------
scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
creds = ServiceAccountCredentials.from_json_keyfile_name("service_account.json", scope)
client = gspread.authorize(creds)

# Open the sheet and load all data
sheet = client.open("HR Knowledge Base").worksheet("HR_QnA")
data = sheet.get_all_records()  # List of dicts: country, category, question, answer

# -------------------------
# Fuzzy matching function
# -------------------------
def get_answer(country, question):
    country = country.lower()
    question = question.lower()
    best_match = None
    highest_score = 0

    for row in data:
        if row['country'].lower() == country:
            score = fuzz.token_sort_ratio(question, row['question'].lower())
            if score > highest_score:
                highest_score = score
                best_match = row

    if highest_score >= 70:  # Threshold for "close enough"
        return best_match['answer']
    else:
        return "Sorry, I don't have an answer for that."

# -------------------------
# Flask routes
# -------------------------
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/ask', methods=['POST'])
def ask():
    user_input = request.json
    country = user_input.get('country', '')
    question = user_input.get('question', '')
    answer = get_answer(country, question)
    return jsonify({"answer": answer})

# -------------------------
if __name__ == '__main__':
    app.run(debug=True)
