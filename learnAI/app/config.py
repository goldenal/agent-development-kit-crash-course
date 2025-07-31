import os
from dotenv import load_dotenv

# Load .env file for local development
load_dotenv()

# Google Cloud Settings
PROJECT_ID = os.environ.get("GCP_PROJECT")
LOCATION = os.environ.get("GCP_REGION", "us-central1")

# Cloud Storage Settings
GCS_BUCKET_NAME = os.environ.get("GCS_BUCKET_NAME")
if not GCS_BUCKET_NAME:
    raise ValueError("GCS_BUCKET_NAME environment variable not set.")

# Cloud Tasks Settings
TASK_QUEUE_ID = os.environ.get("TASK_QUEUE_ID", "course-generation-queue")
WORKER_URL = os.environ.get("WORKER_URL") # URL of the deployed Cloud Run service
if not WORKER_URL:
    print("Warning: WORKER_URL not set. Task creation will fail.")

# Gemini Model Settings
GEMINI_MODEL = "gemini-1.5-pro-preview"
IMAGEN_MODEL = "imagen-3"