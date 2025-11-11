from fastapi import FastAPI, APIRouter, HTTPException, Query
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
import uuid
from datetime import datetime, timezone
# from emergentintegrations.llm.chat import LlmChat, UserMessage


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')


# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]


# Create the main app without a prefix
app = FastAPI()


# IMPORTANT: Add CORS middleware BEFORE including routers
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # <-- Your React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")


# Models
class MentorProfile(BaseModel):
    is_available: bool = True
    expertise: List[str] = []
    years_experience: int = 0
    max_mentees: int = 5
    availability: str = ""


class MenteeProfile(BaseModel):
    seeking_mentor: bool = True
    career_goals: List[str] = []
    skills_to_learn: List[str] = []
    preferred_mentor_type: str = ""


class Experience(BaseModel):
    company: str
    role: str
    duration: str


class Education(BaseModel):
    institution: str
    degree: str
    year: str


class User(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: str
    name: str
    role: str  # student, mentor, both
    college: Optional[str] = ""
    graduation_year: Optional[str] = ""
    current_role: Optional[str] = ""
    bio: Optional[str] = ""
    skills: List[str] = []
    experience: List[Experience] = []
    education: List[Education] = []
    location: Optional[str] = ""
    profile_pic: Optional[str] = ""
    mentor_profile: Optional[MentorProfile] = None
    mentee_profile: Optional[MenteeProfile] = None
    connections: List[str] = []
    connection_requests: List[dict] = []
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class UserCreate(BaseModel):
    email: str
    name: str
    role: str
    college: Optional[str] = ""
    graduation_year: Optional[str] = ""


class UserUpdate(BaseModel):
    name: Optional[str] = None
    college: Optional[str] = None
    graduation_year: Optional[str] = None
    current_role: Optional[str] = None
    bio: Optional[str] = None
    skills: Optional[List[str]] = None
    experience: Optional[List[Experience]] = None
    education: Optional[List[Education]] = None
    location: Optional[str] = None
    profile_pic: Optional[str] = None
    mentor_profile: Optional[MentorProfile] = None
    mentee_profile: Optional[MenteeProfile] = None


class MentorshipRequest(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    mentor_id: str
    mentee_id: str
    status: str = "pending"  # pending, accepted, rejected
    message: str = ""
    compatibility_score: float = 0.0
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class MentorshipRequestCreate(BaseModel):
    mentor_id: str
    mentee_id: str
    message: str


class MentorshipResponse(BaseModel):
    request_id: str
    status: str  # accepted, rejected


class ChatMessage(BaseModel):
    role: str  # user, assistant
    content: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ChatHistory(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    messages: List[ChatMessage] = []
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class AIChatRequest(BaseModel):
    user_id: str
    message: str


class AIChatResponse(BaseModel):
    response: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


# Configure logging EARLY
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# Helper function to calculate compatibility score
def calculate_compatibility(mentor: dict, mentee: dict) -> float:
    score = 0.0
    
    mentor_profile = mentor.get('mentor_profile', {})
    mentee_profile = mentee.get('mentee_profile', {})
    
    # Expertise vs skills to learn (40%)
    mentor_expertise = set(mentor_profile.get('expertise', []))
    skills_to_learn = set(mentee_profile.get('skills_to_learn', []))
    if mentor_expertise and skills_to_learn:
        overlap = len(mentor_expertise.intersection(skills_to_learn))
        score += (overlap / max(len(skills_to_learn), 1)) * 0.4
    
    # Skills alignment (25%)
    mentor_skills = set(mentor.get('skills', []))
    mentee_skills = set(mentee.get('skills', []))
    if mentor_skills and mentee_skills:
        overlap = len(mentor_skills.intersection(mentee_skills))
        score += (overlap / max(len(mentee_skills), 1)) * 0.25
    
    # Experience level (20%)
    years_exp = mentor_profile.get('years_experience', 0)
    if years_exp >= 5:
        score += 0.2
    elif years_exp >= 3:
        score += 0.1
    
    # Location match (15%)
    if mentor.get('location') and mentee.get('location'):
        if mentor['location'].lower() == mentee['location'].lower():
            score += 0.15
    
    return min(score * 100, 100)  # Return as percentage


# Routes
@api_router.get("/")
async def root():
    return {"message": "CareerConnect API"}


# User endpoints
@api_router.post("/users", response_model=User)
async def create_user(user_input: UserCreate):
    # Check if user exists
    existing = await db.users.find_one({"email": user_input.email})
    if existing:
        raise HTTPException(400, "User already exists")
    
    user_dict = user_input.model_dump()
    user = User(**user_dict)
    
    # Initialize profiles based on role
    if user.role in ["mentor", "both"]:
        user.mentor_profile = MentorProfile()
    if user.role in ["student", "both"]:
        user.mentee_profile = MenteeProfile()
    
    doc = user.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    doc['updated_at'] = doc['updated_at'].isoformat()
    
    await db.users.insert_one(doc)
    return user


@api_router.get("/users/{user_id}", response_model=User)
async def get_user(user_id: str):
    user = await db.users.find_one({"id": user_id}, {"_id": 0})
    if not user:
        raise HTTPException(404, "User not found")
    
    # Convert ISO strings back to datetime
    if isinstance(user.get('created_at'), str):
        user['created_at'] = datetime.fromisoformat(user['created_at'])
    if isinstance(user.get('updated_at'), str):
        user['updated_at'] = datetime.fromisoformat(user['updated_at'])
    
    return user


@api_router.put("/users/{user_id}", response_model=User)
async def update_user(user_id: str, update_data: UserUpdate):
    user = await db.users.find_one({"id": user_id}, {"_id": 0})
    if not user:
        raise HTTPException(404, "User not found")
    
    # Update fields
    update_dict = {k: v for k, v in update_data.model_dump().items() if v is not None}
    if update_dict:
        update_dict['updated_at'] = datetime.now(timezone.utc).isoformat()
        await db.users.update_one({"id": user_id}, {"$set": update_dict})
    
    updated_user = await db.users.find_one({"id": user_id}, {"_id": 0})
    if isinstance(updated_user.get('created_at'), str):
        updated_user['created_at'] = datetime.fromisoformat(updated_user['created_at'])
    if isinstance(updated_user.get('updated_at'), str):
        updated_user['updated_at'] = datetime.fromisoformat(updated_user['updated_at'])
    
    return updated_user


@api_router.get("/users", response_model=List[User])
async def search_users(
    query: Optional[str] = Query(None),
    skills: Optional[str] = Query(None),
    college: Optional[str] = Query(None)
):
    filter_query = {}
    if query:
        filter_query["$or"] = [
            {"name": {"$regex": query, "$options": "i"}},
            {"email": {"$regex": query, "$options": "i"}}
        ]
    if skills:
        skill_list = skills.split(",")
        filter_query["skills"] = {"$in": skill_list}
    if college:
        filter_query["college"] = {"$regex": college, "$options": "i"}
    
    users = await db.users.find(filter_query, {"_id": 0}).to_list(100)
    
    for user in users:
        if isinstance(user.get('created_at'), str):
            user['created_at'] = datetime.fromisoformat(user['created_at'])
        if isinstance(user.get('updated_at'), str):
            user['updated_at'] = datetime.fromisoformat(user['updated_at'])
    
    return users


# Mentorship endpoints
@api_router.get("/mentorship/mentors", response_model=List[User])
async def get_mentors(
    expertise: Optional[str] = Query(None),
    available: Optional[bool] = Query(None)
):
    filter_query = {
        "$or": [
            {"role": "mentor"},
            {"role": "both"}
        ]
    }
    
    if expertise:
        filter_query["mentor_profile.expertise"] = {"$in": expertise.split(",")}
    if available is not None:
        filter_query["mentor_profile.is_available"] = available
    
    mentors = await db.users.find(filter_query, {"_id": 0}).to_list(100)
    
    for mentor in mentors:
        if isinstance(mentor.get('created_at'), str):
            mentor['created_at'] = datetime.fromisoformat(mentor['created_at'])
        if isinstance(mentor.get('updated_at'), str):
            mentor['updated_at'] = datetime.fromisoformat(mentor['updated_at'])
    
    return mentors


@api_router.get("/mentorship/matches/{user_id}")
async def get_mentor_matches(user_id: str):
    # Get the mentee
    mentee = await db.users.find_one({"id": user_id}, {"_id": 0})
    if not mentee:
        raise HTTPException(404, "User not found")
    
    # Get all available mentors
    mentors = await db.users.find({
        "$or": [{"role": "mentor"}, {"role": "both"}],
        "mentor_profile.is_available": True,
        "id": {"$ne": user_id}
    }, {"_id": 0}).to_list(100)
    
    # Calculate compatibility scores
    matches = []
    for mentor in mentors:
        score = calculate_compatibility(mentor, mentee)
        if isinstance(mentor.get('created_at'), str):
            mentor['created_at'] = datetime.fromisoformat(mentor['created_at'])
        if isinstance(mentor.get('updated_at'), str):
            mentor['updated_at'] = datetime.fromisoformat(mentor['updated_at'])
        matches.append({
            "mentor": mentor,
            "compatibility_score": round(score, 2)
        })
    
    # Sort by score and return top 5
    matches.sort(key=lambda x: x['compatibility_score'], reverse=True)
    return {"matches": matches[:5]}


@api_router.post("/mentorship/request", response_model=MentorshipRequest)
async def create_mentorship_request(request_input: MentorshipRequestCreate):
    # Verify mentor and mentee exist
    mentor = await db.users.find_one({"id": request_input.mentor_id})
    mentee = await db.users.find_one({"id": request_input.mentee_id})
    
    if not mentor or not mentee:
        raise HTTPException(404, "User not found")
    
    # Calculate compatibility
    score = calculate_compatibility(mentor, mentee)
    
    request_dict = request_input.model_dump()
    request_obj = MentorshipRequest(**request_dict, compatibility_score=score)
    
    doc = request_obj.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    
    await db.mentorship_requests.insert_one(doc)
    return request_obj


@api_router.put("/mentorship/{request_id}/respond")
async def respond_to_mentorship_request(request_id: str, response: MentorshipResponse):
    request_doc = await db.mentorship_requests.find_one({"id": request_id})
    if not request_doc:
        raise HTTPException(404, "Request not found")
    
    await db.mentorship_requests.update_one(
        {"id": request_id},
        {"$set": {"status": response.status}}
    )
    
    # If accepted, add to connections
    if response.status == "accepted":
        await db.users.update_one(
            {"id": request_doc['mentor_id']},
            {"$addToSet": {"connections": request_doc['mentee_id']}}
        )
        await db.users.update_one(
            {"id": request_doc['mentee_id']},
            {"$addToSet": {"connections": request_doc['mentor_id']}}
        )
    
    return {"message": "Request updated", "status": response.status}


@api_router.get("/mentorship/my-requests/{user_id}")
async def get_user_mentorship_requests(user_id: str):
    # Get requests where user is mentor or mentee
    requests = await db.mentorship_requests.find({
        "$or": [
            {"mentor_id": user_id},
            {"mentee_id": user_id}
        ]
    }, {"_id": 0}).to_list(100)
    
    for req in requests:
        if isinstance(req.get('created_at'), str):
            req['created_at'] = datetime.fromisoformat(req['created_at'])
    
    return {"requests": requests}


# AI Career Assistant endpoints
@api_router.post("/ai/chat", response_model=AIChatResponse)
async def ai_chat(chat_request: AIChatRequest):
    try:
        # Get user profile for context
        user = await db.users.find_one({"id": chat_request.user_id}, {"_id": 0})
        if not user:
            raise HTTPException(404, "User not found")
        
        # Get chat history
        chat_history = await db.chat_history.find_one({"user_id": chat_request.user_id}, {"_id": 0})
        
        # Build context-aware system message
        user_context = f"""You are an expert career counselor for Indian college students and early-career professionals.
        
User Profile:
- Name: {user.get('name', 'Student')}
- College: {user.get('college', 'Not specified')}
- Current Role: {user.get('current_role', 'Not specified')}
- Skills: {', '.join(user.get('skills', []))}
- Career Goals: {', '.join(user.get('mentee_profile', {}).get('career_goals', []))}


Provide personalized, practical, and encouraging career advice. Focus on:
- Resume feedback and optimization
- Career path recommendations for Indian job market
- Interview preparation tips
- Skill development guidance
- Mentorship strategies


Be empathetic, supportive, and specific to their profile."""
        
        # Initialize LLM chat
        chat = LlmChat(
            api_key=os.environ.get('EMERGENT_LLM_KEY'),
            session_id=chat_request.user_id,
            system_message=user_context
        ).with_model("openai", "gpt-4o-mini")
        
        # Send message
        user_message = UserMessage(text=chat_request.message)
        response = await chat.send_message(user_message)
        
        # Store in chat history
        if not chat_history:
            chat_history = {
                "id": str(uuid.uuid4()),
                "user_id": chat_request.user_id,
                "messages": [],
                "created_at": datetime.now(timezone.utc).isoformat()
            }
        
        # Add user message and AI response
        chat_history.setdefault('messages', []).extend([
            {
                "role": "user",
                "content": chat_request.message,
                "timestamp": datetime.now(timezone.utc).isoformat()
            },
            {
                "role": "assistant",
                "content": response,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
        ])
        
        # Update database
        await db.chat_history.update_one(
            {"user_id": chat_request.user_id},
            {"$set": chat_history},
            upsert=True
        )
        
        return AIChatResponse(response=response)
    
    except Exception as e:
        logger.error(f"AI chat error: {str(e)}")
        raise HTTPException(500, f"AI service error: {str(e)}")


@api_router.get("/ai/history/{user_id}")
async def get_chat_history(user_id: str):
    chat_history = await db.chat_history.find_one({"user_id": user_id}, {"_id": 0})
    if not chat_history:
        return {"messages": []}
    
    # Convert timestamps
    for msg in chat_history.get('messages', []):
        if isinstance(msg.get('timestamp'), str):
            msg['timestamp'] = datetime.fromisoformat(msg['timestamp'])
    
    return chat_history


# Include the router AFTER middleware is configured
app.include_router(api_router)


@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
