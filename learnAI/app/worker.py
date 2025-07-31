import logging
from flask import Flask, request, jsonify
from google.cloud import tasks_v2
from google.protobuf import timestamp_pb2
import json
import datetime

from . import tools, config
from .models import Course

app = Flask(__name__)
tasks_client = tasks_v2.CloudTasksClient()

def _create_task(endpoint: str, payload: dict, in_seconds: int = 0):
    """Helper to enqueue a new task."""
    task_path = tasks_client.queue_path(config.PROJECT_ID, config.LOCATION, config.TASK_QUEUE_ID)
    task_url = f"{config.WORKER_URL}{endpoint}"

    task = {
        "http_request": {
            "http_method": tasks_v2.HttpMethod.POST,
            "url": task_url,
            "headers": {"Content-type": "application/json"},
            "body": json.dumps(payload).encode(),
        }
    }
    if in_seconds > 0:
        d = datetime.datetime.utcnow() + datetime.timedelta(seconds=in_seconds)
        timestamp = timestamp_pb2.Timestamp()
        timestamp.FromDatetime(d)
        task["schedule_time"] = timestamp

    return tasks_client.create_task(parent=task_path, task=task)

@app.route('/create-curriculum', methods=['POST'])
def handle_create_curriculum():
    data = request.get_json()
    course = Course(**data)

    # 1. Create the curriculum
    curriculum_outline = tools.create_curriculum(course.topic, course.user_profile['difficulty_level'])
    course.curriculum.course_title = curriculum_outline['course_title']
    for i, title in enumerate(curriculum_outline['lessons']):
        course.curriculum.lessons.append({"lesson_number": i + 1, "title": title})

    # 2. Save the initial course structure
    course_id = tools.save_course_to_db(course.model_dump())
    course.id = course_id

    # 3. Enqueue content generation for the first lesson
    _create_task(
        endpoint="/generate-content",
        payload={"course_id": course_id, "lesson_index": 0}
    )
    return jsonify({"status": "curriculum created", "course_id": course_id}), 200

@app.route('/generate-content', methods=['POST'])
def handle_generate_content():
    data = request.get_json()
    course_id = data['course_id']
    lesson_index = data['lesson_index']

    # 1. Fetch the course from DB
    doc = tools.db.collection("courses").document(course_id).get()
    if not doc.exists:
        logging.error(f"Course {course_id} not found.")
        return "Not Found", 404
    course_dict = doc.to_dict()
    lesson = course_dict['curriculum']['lessons'][lesson_index]

    # 2. Generate the lesson content
    content = tools.generate_lesson_content(lesson['title'], course_dict['user_profile'])
    course_dict['curriculum']['lessons'][lesson_index]['content_markdown'] = content

    # 3. Save the updated course
    tools.save_course_to_db(course_dict)

    # 4. If there are more lessons, enqueue the next one
    if lesson_index + 1 < len(course_dict['curriculum']['lessons']):
        _create_task(
            endpoint="/generate-content",
            payload={"course_id": course_id, "lesson_index": lesson_index + 1}
        )
    else:
        logging.info(f"Course generation for {course_id} is complete.")

    return jsonify({"status": f"lesson {lesson_index} generated"}), 200