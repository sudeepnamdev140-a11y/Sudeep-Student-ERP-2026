
import json
import urllib.request
import urllib.error

from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user

chatbot_bp = Blueprint(
    "chatbot",
    __name__,
    url_prefix="/chatbot"
)

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL_NAME = "llama3.2:3b"


@chatbot_bp.route("/ask", methods=["POST"])
@login_required
def ask_chatbot():

    if current_user.role != "student":
        return jsonify({
            "success": False,
            "answer": "This chatbot is available only to students."
        }), 403

    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()

    if not message:
        return jsonify({
            "success": False,
            "answer": "Please enter your question."
        }), 400

    if len(message) > 1000:
        return jsonify({
            "success": False,
            "answer": "Please keep your question within 1000 characters."
        }), 400

    system_prompt = """
    You are an AI Student Support Assistant for a college ERP system.

    Help students with simple and clear answers about:
    - Student admissions
    - ID cards
    - Fees
    - Attendance
    - Examinations
    - Hostel
    - Timetable
    - Faculty
    - Complaints and applications
    - Scholarships and placements

    Give short, friendly and easy-to-understand answers.

    Never invent college rules, fee amounts, dates, or student records.
    You do not have access to actual student database records.
    If you are unsure about official college information,
    ask the student to contact the college administration.

    Guide students to the relevant ERP module whenever possible.
    """

    payload = {
        "model": MODEL_NAME,
        "messages": [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": message
            }
        ],
        "stream": False
    }

    try:
        body = json.dumps(payload).encode("utf-8")

        req = urllib.request.Request(
            OLLAMA_URL,
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        with urllib.request.urlopen(req, timeout=120) as response:
            result = json.loads(response.read().decode("utf-8"))

        answer = result.get("message", {}).get("content", "")

        return jsonify({
            "success": True,
            "answer": answer
        })

    except urllib.error.URLError:
        return jsonify({
            "success": False,
            "answer": "AI service is unavailable. Please make sure Ollama is running."
        }), 503

    except Exception:
        return jsonify({
            "success": False,
            "answer": "Something went wrong. Please try again."
        }), 500
