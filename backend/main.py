# ==================================================
# IMPORTS SECTION
# ==================================================
import json
import os
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from groq import Groq
from pydantic import BaseModel
from pypdf import PdfReader

# ==================================================
# ENVIRONMENT + GROQ CLIENT SETUP
# ==================================================
load_dotenv()
my_api_key = os.getenv("GROQ_API_KEY")

if not my_api_key:
    raise ValueError("API key kaha hai bhai!!!!")

#-----------------------------------------------------------------

client = Groq(api_key=my_api_key)
model = "openai/gpt-oss-120b"


app = FastAPI()

# Allow requests from the deployed frontend (comma-separated FRONTEND_ORIGIN)
raw_origins = os.getenv("FRONTEND_ORIGIN", "")
allowed_origins = [
    origin.strip().rstrip("/")
    for origin in raw_origins.split(",")
    if origin.strip()
] or ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

# ==================================================
# PYDANTIC MODELS
# ==================================================
class Experience(BaseModel):
    company: str | None = None
    role: str | None = None
    duration: str | None = None
    description: str | None = None
    skills_used: list[str] = []

class Resume(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    summary: str | None = None
    total_experience_years: float | None = None
    skills: list[str] = []
    experiences: list[Experience] = []
    education: list[str] = []
    projects: list[str] = []
    achievements: list[str] = []
    certifications: list[str] = []

resume_schema = Resume.model_json_schema()

class ChatRequest(BaseModel):
    question: str

# ==================================================
# AI FUNCTIONS
# ==================================================

# Candidate ko represent karke answer dene wala function
def ask_candidate(question: str, resume: Resume):
    system_prompt = f"""
You are an AI assistant representing a job candidate.
Below is everything you know about the candidate.
{resume.model_dump_json(indent=2)}
Rules:
1. Answer only using this information.
2. Never hallucinate.
3. If information is unavailable,
say
"I don't have enough information to answer that."
4. Be professional.
5. Answer as if HR is interviewing this candidate.
6. If asked about work experience and the candidate has no formal work experience listed, briefly state that no formal work or internship experience is listed and highlight relevant hands-on projects instead.
7. Format answers cleanly using Markdown (short headings, bullet points, and bold labels where helpful).
"""
    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": question
            }
        ]
    )
    return response.choices[0].message.content

# Resume ko parse karke structured data banane wala function
def parse_resume(resume_text):
    system_prompt = f"""
    You are an expert resume parser.
    Extract information from the resume based on its meaning,
    not only based on exact section headings.
    Different resumes may use different headings.
    For example:
    - Experience
    - Professional Experience
    - Work History
    - Employment
    - Internships
    These may all contain relevant experience.
    Skills may also appear in the skills section, work experience,
    internships or projects.
    Return ONLY valid JSON matching this schema:
    {resume_schema}
    Important rules:
    1. Do not invent information.
    2. If a value is not available, return null.
    3. If a list has no information, return an empty list.
    4. Include internships inside experiences.
    5. Extract skills mentioned across the entire resume.
    6. Extract the candidate's summary or objective into summary, and achievements, awards, or activities into achievements.
    """
    user_prompt = f"""
    Parse the following resume:
    {resume_text}
    """
    message_system = {
        "role": "system",
        "content": system_prompt
    }
    message_user = {
        "role": "user",
        "content": user_prompt
    }
    messages = [message_system, message_user]
    response_format = {
        "type": "json_object"
    }
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        response_format=response_format
    )
    raw_output = response.choices[0].message.content
    data = json.loads(raw_output)
    resume = Resume(**data)
    return resume

# ==================================================
# PDF READING FUNCTION
# ==================================================
def read_pdf(file_path: Path):
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text

# ==================================================
# FASTAPI ROUTES
# ==================================================

RESUME_PATH = Path(__file__).resolve().parent / "my_resume.pdf"
DIST_DIR = Path(__file__).resolve().parent.parent / "frontend" / "dist"
if (DIST_DIR / "assets").exists():
    app.mount("/assets", StaticFiles(directory=DIST_DIR / "assets"), name="assets")


@app.get("/favicon.svg")
def favicon():
    icon_file = DIST_DIR / "favicon.svg"
    if icon_file.exists():
        return FileResponse(icon_file, media_type="image/svg+xml")
    return Response(status_code=404)


@app.get("/")
def home():
    index_file = DIST_DIR / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    return {"message": "Ye home page hai"}


@app.post("/chat")
def chat(request: ChatRequest):
    resume_text = read_pdf(RESUME_PATH)
    resume = parse_resume(resume_text)
    answer = ask_candidate(request.question, resume)
    return {
        "answer": answer
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

