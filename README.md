
# Ask My Resume

I built this Generative AI mini project as part of my AI/ML learning journey. The idea was simple: what if you could chat with my resume?

**[Try the live demo](https://frontend-rouge-nine-64.vercel.app/)**

You can ask questions like:

- What machine learning projects has Avinash built?
- Which tools has he used to build web apps?
- What is he studying?

## How it works

1. The React chat interface sends your question to a FastAPI endpoint.
2. The backend reads `backend/my_resume.pdf` with pypdf and uses an LLM through the Groq API to extract a structured profile.
3. Pydantic validates the profile. The model then answers using that profile and is prompted to say when information is missing.

## What I learned

I practiced turning PDF text into structured data, writing prompts that keep answers focused on the resume, and connecting a React frontend to a Python backend.

## Run locally

You'll need Python 3.14+, uv, Node.js with npm, and a Groq API key.

Create a `.env` file in the project root with `GROQ_API_KEY=your_key_here`. Keep this file out of Git.

Start the backend from the project root:

```bash
uv run python backend/main.py
```

In a second terminal, start the frontend from the project root:

```bash
cd frontend
npm ci
npm run dev
```

Open the local URL printed by Vite.

To try your own resume, replace `backend/my_resume.pdf` locally with a text-based PDF. The app sends resume text and questions to Groq, so use a copy you're comfortable sharing.
