# from flask import Flask, request, Response

# app = Flask(__name__)

# BASE_URL = "https://nona-illusionary-dollishly.ngrok-free.dev"

# # ---------------- STEP 1: MAIN MENU ----------------
# @app.route("/ivr", methods=["GET", "POST"])
# def ivr():
#     print("\n📞 CALL STARTED - /ivr HIT")

#     return Response(f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#     <Gather numDigits="1" timeout="10" action="{BASE_URL}/select-item" method="POST">
#         <Say voice="alice">
#             Welcome to our store.
#             Press 1 for Pizza.
#             Press 2 for Burger.
#         </Say>
#     </Gather>

#     <Say>
#         No input received. Goodbye.
#     </Say>
# </Response>""", mimetype="text/xml")


# # ---------------- STEP 2: ITEM SELECT ----------------
# @app.route("/select-item", methods=["POST"])
# def select_item():
#     digit = request.form.get("Digits")

#     print(f"🎯 USER PRESSED: {digit}")

#     if digit == "1":
#         item = "Pizza"
#     elif digit == "2":
#         item = "Burger"
#     else:
#         return twiml("Invalid choice. Goodbye!")

#     print(f"🍔 ITEM SELECTED: {item}")

#     return Response(f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#     <Gather numDigits="2" timeout="10" action="{BASE_URL}/confirm-order?item={item}" method="POST">
#         <Say voice="alice">
#             You selected {item}. Enter quantity now.
#         </Say>
#     </Gather>

#     <Say>
#         No input received. Goodbye.
#     </Say>
# </Response>""", mimetype="text/xml")


# # ---------------- STEP 3: CONFIRM ORDER ----------------
# @app.route("/confirm-order", methods=["POST"])
# def confirm_order():
#     item = request.args.get("item")
#     quantity = request.form.get("Digits")

#     print(f"📦 ORDER RECEIVED: {quantity} x {item}")

#     if not quantity:
#         return twiml("No quantity received. Goodbye!")

#     return Response(f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#     <Say voice="alice">
#         Your order for {quantity} {item}s has been placed successfully.
#         Thank you for ordering.
#     </Say>
# </Response>""", mimetype="text/xml")


# # ---------------- HELPER ----------------
# def twiml(message):
#     return Response(f"""<?xml version="1.0" encoding="UTF-8"?>
# <Response>
#     <Say voice="alice">{message}</Say>
# </Response>""", mimetype="text/xml")


# # ---------------- RUN SERVER ----------------
# if __name__ == "__main__":
#     print("🚀 Flask IVR Running on port 5000")
#     app.run(host="0.0.0.0", port=5000, debug=True)





from flask import Flask, request, Response
import requests

app = Flask(__name__)

MODEL_URL = "http://192.168.0.243:9090/v1/chat/completions"


# memory per call
memory = {}


# ---------------- START ----------------
@app.route("/ivr", methods=["GET", "POST"])
def ivr():
    return Response("""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Gather input="speech" action="/chat" method="POST" timeout="8">
        <Say voice="Polly.Amy">
            Hi, I am your assistant. You can ask me a questions or start a conversations.
        </Say>
    </Gather>
</Response>""", mimetype="text/xml")


# ---------------- CHAT LOOP ----------------
@app.route("/chat", methods=["POST"])
def chat():
    user_text = request.form.get("SpeechResult")
    call_sid = request.form.get("CallSid", "default")

    print("USER:", user_text)

    if not user_text:
        return twiml("I did not hear you.")

    try:
        response = requests.post(MODEL_URL, json={
            "messages": [
                {
                    "role": "system",
                    "content": "You are a helpful voice assistant. Keep replies short and natural."
                },
                {
                    "role": "user", 
                    "content": user_text
                }
            ],
            "max_tokens": 70,   
            "temperature": 0.8
        }, timeout=6)

        data = response.json()
        answer = data["choices"][0]["message"]["content"]

    except Exception as e:
        print("MODEL ERROR:", e)
        answer = "Sorry, I am having trouble responding."

    print("BOT:", answer)

    return Response(f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Say voice="Polly.Amy">{answer}</Say>

    <Gather input="speech" action="/chat" method="POST" timeout="6">
    </Gather>
</Response>""", mimetype="text/xml")


# ---------------- REPEAT ----------------
def repeat():
    return Response("""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Gather input="speech" action="/chat" method="POST" timeout="8">
        <Say voice="alice">
            I didn't hear you. Please say again.
        </Say>
    </Gather>
</Response>""", mimetype="text/xml")


# ---------------- RUN ----------------
if __name__ == "__main__":
    print("🚀 Conversational Voice Bot Running")
    app.run(host="0.0.0.0", port=5000, debug=True)