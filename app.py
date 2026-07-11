from flask import Flask, request, jsonify, render_template
import os
from groq import Groq

app = Flask(__name__)

# Initialize Groq client
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/get-hint', methods=['POST'])
def get_hint():
    data = request.json
    user_input = data.get('problem', '').strip()
    hint_type = data.get('type', 'full')
    language = data.get('language', 'Python')

    # Force the AI to classify input before answering
    if hint_type == 'short':
        system_instruction = f"""You are a strict DSA Tutor. 
        1. If the user greets you, be polite.
        2. If the user provides a problem, give ONLY a one-sentence conceptual hint for {language}.
        3. STRICT RULE: DO NOT write any code blocks, function signatures, or variable initializations. If you write code, you fail your task."""
    
    else:
        system_instruction = f"""You are a strict DSA Tutor.
        1. If the user greets you, be polite.
        2. If the user provides a problem, provide a detailed hint using exactly these headers: ### 🎯 The Goal, ### 💡 Real-World Analogy, ### 🧠 Step-by-Step Logic, ### 🚀 Where to Start.
        3. STRICT RULE: NEVER write code blocks. Do not provide 'def function_name():' or any code implementation. Explain the logic using plain English and pseudocode concepts only. Focus on complexity and strategy."""

    try:
        completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": user_input}
            ],
            model="llama-3.1-8b-instant",
            temperature=0.2 # Lower temperature helps it follow instructions more strictly
        )

        return jsonify({"hint": completion.choices[0].message.content})
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)