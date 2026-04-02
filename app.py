from flask import Flask, request, jsonify, render_template
from openai import OpenAI
import os
from dotenv import load_dotenv
import json

# Load environment variables
load_dotenv()

app = Flask(__name__)

# OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Load restaurant data
with open("data/restaurant_faq.txt", "r", encoding="utf-8") as f:
    context = f.read()

# In-memory booking storage
bookings = []


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    user_message = request.json.get("message", "").strip()
    user_message_lower = user_message.lower()

    # 🌍 STEP 1: Detect language automatically
    lang_prompt = f"""
    Detect the language of this message.
    Return only 'en' or 'fi'.

    Message: {user_message}
    """

    try:
        lang_response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[{"role": "user", "content": lang_prompt}],
            temperature=0
        )

        language = lang_response.choices[0].message.content.strip().lower()
        if language not in ["en", "fi"]:
            language = "en"
    except:
        language = "en"

    # 🧠 STEP 2: Try booking extraction FIRST (if message contains number)
    if any(char.isdigit() for char in user_message):
        try:
            extraction_prompt = f"""
            Extract booking details from the message.

            Return ONLY JSON:
            {{
              "date": "",
              "time": "",
              "people": ""
            }}

            Message: {user_message}
            """

            extraction = client.chat.completions.create(
                model="gpt-4.1-mini",
                messages=[{"role": "user", "content": extraction_prompt}],
                temperature=0
            )

            raw = extraction.choices[0].message.content.strip()

            # Clean markdown if present
            if raw.startswith("```"):
                raw = raw.replace("```json", "").replace("```", "").strip()

            booking_data = json.loads(raw)

            bookings.append(booking_data)

            return jsonify({
                "reply": (
                    f"✅ Booking confirmed!\n\n📅 Date: {booking_data['date']}\n⏰ Time: {booking_data['time']}\n👥 People: {booking_data['people']}"
                    if language == "en"
                    else f"✅ Varaus vahvistettu!\n\n📅 Päivä: {booking_data['date']}\n⏰ Aika: {booking_data['time']}\n👥 Henkilöt: {booking_data['people']}"
                )
            })

        except:
            pass  # fallback if extraction fails

    # 📅 STEP 3: Booking intent (if no details yet)
    if any(word in user_message_lower for word in [
        "book", "reservation", "table",
        "varaa", "varata", "pöytä"
    ]):
        return jsonify({
            "reply": (
                "📅 Please provide:\n- Date\n- Time\n- Number of people\n\nExample: Tomorrow 7pm for 2 people"
                if language == "en"
                else "📅 Anna varauksen tiedot:\n- Päivä\n- Aika\n- Henkilömäärä\n\nEsimerkki: Huomenna klo 19 kahdelle"
            )
        })

    # 💬 STEP 4: Normal chatbot response
    try:
        prompt = f"""
        You are a professional restaurant assistant.

        Detect the language of the user and respond in the SAME language.

        Be friendly, short, and helpful.

        Restaurant Info:
        {context}

        User: {user_message}
        Assistant:
        """

        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7
        )

        reply = response.choices[0].message.content.strip()

        return jsonify({"reply": reply})

    except:
        return jsonify({
            "reply": "⚠️ Something went wrong."
        })


# 🔍 View bookings (for testing)
@app.route("/bookings")
def view_bookings():
    return jsonify(bookings)


if __name__ == "__main__":
    app.run(debug=True)