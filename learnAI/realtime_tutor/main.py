from flask import Flask, request, jsonify
from google.cloud import firestore
# The Gemini Live API is conceptual here.
# In a real scenario, you would use the Gemini API with streaming capabilities.
import google.generativeai as genai

app = Flask(__name__)

# Replace with your Project ID
PROJECT_ID = "your-gcp-project-id"

def get_course_context(course_id: str) -> str:
    """Retrieves the full text content of a course from Firestore."""
    db = firestore.Client(project=PROJECT_ID)
    doc_ref = db.collection("courses").document(course_id)
    doc = doc_ref.get()
    if not doc.exists:
        return None

    course_data = doc.to_dict()
    # Combine all lesson content into a single context string
    full_text = f"Course Title: {course_data['curriculum']['course_title']}\n\n"
    for lesson in course_data['curriculum']['lessons']:
        full_text += f"## {lesson['title']}\n{lesson['content_markdown']}\n\n"
    return full_text

@app.route("/tutor", methods=["POST"])
def tutor_session():
    """
    Handles a real-time conversational turn with the Q&A agent.
    This is a simplified example. A real implementation would use WebSockets
    and a streaming-capable Gemini model.
    """
    data = request.get_json()
    course_id = data.get("courseId")
    user_query = data.get("query")
    conversation_history = data.get("history", [])

    if not course_id or not user_query:
        return jsonify({"error": "courseId and query are required"}), 400

    course_context = get_course_context(course_id)
    if not course_context:
        return jsonify({"error": "Course not found"}), 404

    model = genai.GenerativeModel('gemini-1.5-pro-preview')

    system_instruction = f"""
    You are a friendly and helpful tutor for a course.
    Your knowledge is strictly limited to the following course content.
    Do not answer questions outside of this context.
    Ground your responses in the provided course text, and use the analogies and tone from the course.

    COURSE CONTEXT:
    ---
    {course_context}
    ---
    """

    # We append the new query to the history for context
    conversation_history.append({"role": "user", "parts": [user_query]})

    # In a real Gemini Live implementation, this would be a streaming session.
    # Here, we simulate a single turn.
    response = model.generate_content(
        conversation_history,
        system_instruction=system_instruction
    )

    agent_response = response.text
    conversation_history.append({"role": "model", "parts": [agent_response]})

    return jsonify({
        "response": agent_response,
        "history": conversation_history
    })

if __name__ == "__main__":
    # To run this locally:
    # 1. Ensure you have a course in your Firestore DB.
    # 2. Run this script: `python realtime_tutor/main.py`
    # 3. Send a POST request to http://127.0.0.1:8080/tutor
    app.run(debug=True, port=8080)