import logging
import uuid
import re
from google.cloud import firestore, storage
import google.generativeai as genai
from vertexai.preview.vision_models import ImageGenerationModel
from tenacity import retry, stop_after_attempt, wait_exponential

from . import config
from .models import UserProfile

# Configure structured logging
logging.basicConfig(level=logging.INFO)

# Initialize clients once
db = firestore.Client(project=config.PROJECT_ID)
storage_client = storage.Client(project=config.PROJECT_ID)
genai.configure(api_key=os.environ.get("GEMINI_API_KEY")) # Use API Key for Gemini

# Use tenacity for automatic retries on API calls
@retry(wait=wait_exponential(multiplier=1, min=4, max=60), stop=stop_after_attempt(3))
def _generate_with_gemini(prompt: str, is_json: bool = False) -> str | dict:
    """Helper function for retriable Gemini calls."""
    try:
        model = genai.GenerativeModel(config.GEMINI_MODEL)
        response = model.generate_content(prompt)
        return response.json() if is_json else response.text
    except Exception as e:
        logging.error(f"Gemini API call failed: {e}")
        raise

# --- Refactored Tools ---

def create_curriculum(topic: str, difficulty: str) -> dict:
    logging.info(f"Creating curriculum for topic: {topic}")
    prompt = f"..." # Same prompt as before
    return _generate_with_gemini(prompt, is_json=True)

def generate_lesson_content(lesson_title: str, user_profile_dict: dict) -> str:
    logging.info(f"Generating content for lesson: {lesson_title}")
    user_profile = UserProfile(**user_profile_dict)
    # 1. Get analogies (internal call, but could be another task)
    analogy_prompt = f"..." # Same prompt as before
    analogies = _generate_with_gemini(analogy_prompt, is_json=True).get("analogies", [])

    # 2. Generate content with placeholders
    content_prompt = f"..." # Same prompt as before
    content_with_placeholders = _generate_with_gemini(content_prompt)

    # 3. Generate images and replace placeholders
    final_content = content_with_placeholders
    for match in re.finditer(r"\[IMAGE: (.*?)\]", content_with_placeholders):
        image_prompt = match.group(1)
        try:
            image_url = generate_visual_asset(image_prompt)
            final_content = final_content.replace(match.group(0), f"![{image_prompt}]({image_url})")
        except Exception as e:
            logging.error(f"Failed to generate image for '{image_prompt}': {e}")
            final_content = final_content.replace(match.group(0), "*[Image generation failed]*")
    return final_content

@retry(wait=wait_exponential(multiplier=1, min=4, max=60), stop=stop_after_attempt(3))
def generate_visual_asset(prompt: str) -> str:
    logging.info(f"Generating image for prompt: '{prompt}'")
    try:
        model = ImageGenerationModel.from_pretrained(config.IMAGEN_MODEL)
        images = model.generate_images(prompt=prompt, number_of_images=1)
        image_data = images[0]._image_bytes

        bucket = storage_client.bucket(config.GCS_BUCKET_NAME)
        blob = bucket.blob(f"course-images/{uuid.uuid4()}.png")
        blob.upload_from_string(image_data, content_type="image/png")
        return blob.public_url
    except Exception as e:
        logging.error(f"Imagen API call failed: {e}")
        raise

def save_course_to_db(course_data: dict) -> str:
    course_id = course_data.get('id', str(uuid.uuid4()))
    course_data['id'] = course_id
    logging.info(f"Saving course {course_id} to Firestore.")
    try:
        doc_ref = db.collection("courses").document(course_id)
        doc_ref.set(course_data)
        return course_id
    except Exception as e:
        logging.error(f"Firestore write failed: {e}")
        raise