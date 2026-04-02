from flask import Flask, request, jsonify, render_template
from openai import OpenAI
import os
from dotenv import load_dotenv
import json
import re

load_dotenv()

app = Flask(__name__)

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# 📄 Your restaurant knowledge (VERY IMPORTANT)
with open("data/restaurant_faq.txt", "r", encoding="utf-8") as f:
    context = f.read()

bookings = []

state = {
    "active": False,
    "date": None,
    "time": None,
    "people": None
}


# 🔧 Basic extraction (only for control, not reply)
def extract_info(msg):
    msg = msg.lower()

    date = None
    time = None
    people = None

    if "tomorrow" in msg:
        date = "tomorrow"
    elif "today" in msg:
        date = "today"

    time_match = re.search(r'(\d{1,2})\s?(am|pm)', msg)
    if time_match:
        hour = int(time_match.group(1))
        if time_match.group(2) == "pm" and hour != 12:
            hour += 12
        time = f"{hour:02d}:00"

    people_match = re.search(r'\b\d+\b', msg)
    if people_match:
        people = people_match.group()

    return date, time, people


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    user_message = request.json.get("message", "").strip()
    msg = user_message.lower()

    # 🧠 STEP 1: Detect intent using LLM
    try:
        intent_res = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[{
                "role": "user",
                "content": f"""
                Classify intent of this message into one of:
                - booking
                - general

                Message: {user_message}

                Return ONLY one word.
                """
            }],
            temperature=0
        )

        intent = intent_res.choices[0].message.content.strip().lower()

    except:
        intent = "general"

    # 🔥 Activate booking if detected
    if intent == "booking":
        state["active"] = True

    # =====================================
    # 🔒 BOOKING FLOW (CONTROLLED)
    # =====================================
    if state["active"]:

        # extract structured data
        d, t, p = extract_info(msg)

        if d:
            state["date"] = d
        if t:
            state["time"] = t
        if p:
            state["people"] = p

        # 🧠 Ask missing using LLM
        if not state["date"] or not state["time"] or not state["people"]:

            missing = []
            if not state["date"]:
                missing.append("date")
            if not state["time"]:
                missing.append("time")
            if not state["people"]:
                missing.append("number of people")

            try:
                response = client.chat.completions.create(
                    model="gpt-4.1-mini",
                    messages=[{
                        "role": "user",
                        "content": f"""
                        You are a restaurant assistant.

                        Ask the user politely for: {missing[0]}.

                        Keep it short and natural.
                        """
                    }],
                    temperature=0.7
                )

                reply = response.choices[0].message.content.strip()

                return jsonify({"reply": reply})

            except:
                return jsonify({"reply": "Please provide missing details."})

        # ✅ Confirm booking (LLM generated)
        booking = {
            "date": state["date"],
            "time": state["time"],
            "people": state["people"]
        }

        bookings.append(booking)

        # reset
        state["active"] = False
        state["date"] = None
        state["time"] = None
        state["people"] = None

        try:
            response = client.chat.completions.create(
                model="gpt-4.1-mini",
                messages=[{
                    "role": "user",
                    "content": f"""
                    Confirm this reservation in a friendly way:

                    Date: {booking['date']}
                    Time: {booking['time']}
                    People: {booking['people']}
                    """
                }],
                temperature=0.7
            )

            reply = response.choices[0].message.content.strip()

            return jsonify({"reply": reply})

        except:
            return jsonify({"reply": "Booking confirmed."})

    # =====================================
    # 💬 GENERAL CHAT (LLM ONLY)
    # =====================================
    try:
        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[{
                "role": "user",
                "content": f"""
                You are a professional restaurant assistant.

                Use ONLY the information below:

                {context}

                Answer the user naturally and helpfully.

                User: {user_message}
                """
            }],
            temperature=0.7
        )

        reply = response.choices[0].message.content.strip()

        return jsonify({"reply": reply})

    except:
        return jsonify({"reply": "⚠️ Error"})


@app.route("/bookings")
def view_bookings():
    return jsonify(bookings)


if __name__ == "__main__":
    app.run(debug=True)