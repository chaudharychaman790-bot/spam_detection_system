from flask import Flask, render_template, request, jsonify
import pickle
from db_config import get_db_connection

app = Flask(__name__)

# Load model
model = pickle.load(open('model.pkl', 'rb'))
vectorizer = pickle.load(open('vectorizer.pkl', 'rb'))

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    data = request.json['message']
    
    vec = vectorizer.transform([data])
    result = model.predict(vec)[0]

    prediction = "Spam" if result == 1 else "Ham"

    # Save to DB
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO messages (text, prediction) VALUES (%s, %s)",
        (data, prediction)
    )
    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({'prediction': prediction})

if __name__ == '__main__':
    app.run(debug=True)