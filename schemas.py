from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime

# --- AI Sign Prediction ---
class SignPredictResponse(BaseModel):
    class_id: int
    class_name: str
    category: str
    description: str


# --- Auth & User ---
class UserRegister(BaseModel):
    email: EmailStr
    username: str
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    created_at: datetime

    class Config:
        from_attributes = True

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "Bearer"

class RefreshTokenRequest(BaseModel):
    refresh_token: str

class RefreshTokenResponse(BaseModel):
    access_token: str
    token_type: str = "Bearer"

class UserStats(BaseModel):
    passed_exams: int
    avg_score: float

class UserMeResponse(BaseModel):
    id: int
    email: str
    username: str
    stats: UserStats


# --- Questions & Options ---
class AnswerOptionResponse(BaseModel):
    id: int
    text: str

    class Config:
        from_attributes = True

class QuestionResponse(BaseModel):
    id: int
    text: str
    image: Optional[str] = None
    options: List[AnswerOptionResponse]

    class Config:
        from_attributes = True

class QuestionListResponse(BaseModel):
    items: List[QuestionResponse]

class QuestionDetailResponse(BaseModel):
    id: int
    text: str
    explanation: Optional[str] = None
    correct_option_id: Optional[int] = None
    options: List[AnswerOptionResponse]

    class Config:
        from_attributes = True


# --- Exams ---
class ExamStartResponse(BaseModel):
    exam_id: int
    total_questions: int
    questions: List[QuestionResponse]

class ExamAnswerRequest(BaseModel):
    question_id: int
    chosen_option_id: int

class ExamAnswerResponse(BaseModel):
    is_correct: bool
    explanation: Optional[str] = None

class ExamFinishResponse(BaseModel):
    exam_id: int
    score: int
    total: int
    is_passed: bool
    status: str


# --- Videos & Social ---
class VideoResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    url: str
    views_count: int

    class Config:
        from_attributes = True

class CommentCreate(BaseModel):
    text: str
    question_id: Optional[int] = None
    video_id: Optional[int] = None

class CommentResponse(BaseModel):
    id: int
    user_id: int
    text: str
    created_at: datetime

    class Config:
        from_attributes = True

class LikeCreate(BaseModel):
    question_id: Optional[int] = None
    video_id: Optional[int] = None
    comment_id: Optional[int] = None
