from pydantic import BaseModel, Field
from typing import Optional, Literal, List

# --- User Profile Models ---
class UserProfile(BaseModel):
    interests_hobbies: list[str]
    difficulty_level: Literal["Beginner", "Intermediate", "Advanced"]
    user_persona: Literal["Student", "Working Professional", "Hobbyist"]
    career: Optional[str] = None
    age_bracket: Literal["13-17", "18-25", "26-40", "41+"]

class UserRequest(BaseModel):
    topic: str
    user_profile: UserProfile

# --- Course Models ---
class Lesson(BaseModel):
    lesson_number: int
    title: str
    content_markdown: str = "" # Content is now generated later

class Curriculum(BaseModel):
    course_title: str
    lessons: List[Lesson]

class Course(BaseModel):
    id: Optional[str] = None
    topic: str
    user_profile: dict
    curriculum: Curriculum
    