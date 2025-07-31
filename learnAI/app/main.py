from flask import Flask, request, jsonify
import uuid
from .models import UserRequest, Course, Curriculum
from .worker import _create_task

app = Flask(__name__)

@app.route('/start-course-generation', methods=['POST'])
def start_course_generation():
    """HTTP-triggered function to start the course generation workflow."""
    try:
        user_request = UserRequest(**request.get_json())
    except Exception as e:
        return jsonify({"error": f"Invalid request format: {e}"}), 400

    # Create the initial Course object
    initial_course = Course(
        id=str(uuid.uuid4()),
        topic=user_request.topic,
        user_profile=user_request.user_profile.model_dump(),
        curriculum=Curriculum(course_title="", lessons=[])
    )

    # Enqueue the first task in the workflow
    _create_task(
        endpoint="/create-curriculum",
        payload=initial_course.model_dump()
    )

    return jsonify({
        "message": "Course generation process started.",
        "course_id": initial_course.id
    }), 202 # 202 Accepted: The request is accepted for processing.