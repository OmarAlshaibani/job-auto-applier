import json
import os
import asyncio
from functools import partial
from config import settings

try:
    import openai
except ImportError:
    openai = None

try:
    import ollama as ollama_client
except ImportError:
    ollama_client = None


class AIService:
    def __init__(self):
        self.provider = settings.AI_PROVIDER

    async def _call_llm(self, system_prompt: str, user_prompt: str) -> str:
        if self.provider == "openai" and openai:
            client = openai.AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
            response = await client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.7,
                max_tokens=4000,
            )
            return response.choices[0].message.content or ""

        elif self.provider == "ollama" and ollama_client:
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                partial(
                    ollama_client.chat,
                    model=settings.OLLAMA_MODEL,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                ),
            )
            return response["message"]["content"]

        else:
            return "[AI service not configured. Set AI_PROVIDER and API keys in .env]"

    def _read_cv(self, cv_path: str | None) -> str:
        if not cv_path or not os.path.exists(cv_path):
            return ""
        ext = os.path.splitext(cv_path)[1].lower()
        if ext == ".pdf":
            try:
                from PyPDF2 import PdfReader
                reader = PdfReader(cv_path)
                return "\n".join(page.extract_text() or "" for page in reader.pages)
            except Exception:
                return ""
        elif ext in (".docx", ".doc"):
            try:
                from docx import Document
                doc = Document(cv_path)
                return "\n".join(p.text for p in doc.paragraphs)
            except Exception:
                return ""
        return ""

    async def optimize_cv(self, cv_path: str | None, job_description: str, job_title: str) -> dict:
        cv_text = self._read_cv(cv_path)
        if not cv_text:
            cv_text = "[No CV uploaded yet - please upload your CV first]"

        system_prompt = """You are an expert ATS (Applicant Tracking System) optimizer. 
Analyze the CV against the job description and provide:
1. An optimized version of the CV text that will pass ATS screening
2. A match score from 0-100
3. Keywords that matched
4. Keywords that are missing
5. Specific suggestions to improve the CV

Respond in JSON format:
{
    "optimized_text": "...",
    "score": 85,
    "keywords_matched": ["python", "react"],
    "keywords_missing": ["kubernetes", "aws"],
    "suggestions": ["Add more quantifiable achievements", "Include relevant certifications"]
}"""

        user_prompt = f"""Job Title: {job_title}

Job Description:
{job_description}

Current CV:
{cv_text}

Optimize this CV to pass ATS screening for this specific job."""

        response = await self._call_llm(system_prompt, user_prompt)
        try:
            start = response.find("{")
            end = response.rfind("}") + 1
            if start >= 0 and end > start:
                return json.loads(response[start:end])
        except (json.JSONDecodeError, ValueError):
            pass

        return {
            "optimized_text": response,
            "score": 0,
            "keywords_matched": [],
            "keywords_missing": [],
            "suggestions": ["Could not parse AI response"],
        }

    async def generate_cover_letter(self, user, job_title: str, company: str, job_description: str) -> str:
        cv_text = self._read_cv(user.cv_path) if user.cv_path else ""
        template = user.cover_letter_template or ""

        system_prompt = """You are a professional career coach. Write a compelling, 
personalized cover letter that highlights relevant experience and skills for the specific job.
Keep it concise (3-4 paragraphs), professional, and tailored to the company."""

        user_prompt = f"""Write a cover letter for:

Job Title: {job_title}
Company: {company}
Job Description: {job_description}

Applicant Name: {user.full_name}
Skills: {user.skills or 'Not specified'}
Experience: {user.experience or 'See CV'}

CV Content:
{cv_text[:2000]}

{"Template to follow:" + template if template else ""}

Write the cover letter now."""

        return await self._call_llm(system_prompt, user_prompt)

    async def parse_cv(self, cv_path: str | None) -> dict:
        cv_text = self._read_cv(cv_path)
        if not cv_text:
            return {"error": "No CV content found"}

        system_prompt = """You are a CV parser. Extract structured information from this CV.
Return ONLY valid JSON with these fields (use empty string if not found):
{
    "full_name": "",
    "phone": "",
    "email": "",
    "address": "",
    "city": "",
    "country": "",
    "linkedin_url": "",
    "github_url": "",
    "portfolio_url": "",
    "skills": "",
    "experience": "",
    "education": "",
    "languages": "",
    "certifications": ""
}
For skills, languages, certifications: return comma-separated strings.
For experience and education: return a brief summary text."""

        response = await self._call_llm(system_prompt, f"Parse this CV:\n\n{cv_text}")
        try:
            start = response.find("{")
            end = response.rfind("}") + 1
            if start >= 0 and end > start:
                return json.loads(response[start:end])
        except (json.JSONDecodeError, ValueError):
            pass
        return {"error": "Could not parse CV"}

    async def review_profile_field(self, field_name: str, field_value: str, user_skills: str = "", user_experience: str = "") -> dict:
        system_prompt = """You are a career coach reviewing a job applicant's profile.
Give honest, helpful feedback on the content they wrote. Be specific.
Return JSON:
{
    "rating": "good/needs_improvement/poor",
    "score": 75,
    "feedback": "Your detailed feedback here",
    "improved_version": "A better version of their text",
    "tips": ["tip1", "tip2"]
}"""

        user_prompt = f"""Review this profile field:

Field: {field_name}
Content: {field_value}

{f"Their skills: {user_skills}" if user_skills else ""}
{f"Their experience: {user_experience}" if user_experience else ""}

Give feedback and an improved version."""

        response = await self._call_llm(system_prompt, user_prompt)
        try:
            start = response.find("{")
            end = response.rfind("}") + 1
            if start >= 0 and end > start:
                return json.loads(response[start:end])
        except (json.JSONDecodeError, ValueError):
            pass
        return {"rating": "unknown", "score": 0, "feedback": response, "improved_version": "", "tips": []}

    async def generate_full_cv(self, user) -> str:
        cv_text = self._read_cv(user.cv_path) if user.cv_path else ""

        system_prompt = """You are a professional CV writer. Generate a polished, ATS-friendly CV in clean text format.
Use clear sections: CONTACT, SUMMARY, SKILLS, EXPERIENCE, EDUCATION, CERTIFICATIONS, LANGUAGES.
Make it professional, concise, and optimized for ATS systems. 
Use bullet points, quantified achievements, and strong action verbs.
If some information is missing, skip that section rather than making things up."""

        user_prompt = f"""Generate a professional CV for this person:

Name: {user.full_name}
Email: {user.email}
Phone: {user.phone or 'Not provided'}
Address: {user.address or ''}, {user.city or ''}, {user.country or ''}
LinkedIn: {user.linkedin_url or 'Not provided'}
GitHub: {user.github_url or 'Not provided'}
Portfolio: {user.portfolio_url or 'Not provided'}

Skills: {user.skills or 'Not provided'}
Experience: {user.experience or 'Not provided'}
Education: {user.education or 'Not provided'}
Languages: {user.languages or 'Not provided'}
Certifications: {user.certifications or 'Not provided'}

{f"Current CV content for reference:{chr(10)}{cv_text[:3000]}" if cv_text else ""}

Generate a polished, complete CV now."""

        return await self._call_llm(system_prompt, user_prompt)

    async def analyze_job_requirements(self, job_description: str) -> dict:
        system_prompt = """Analyze this job description and extract structured requirements.
Return JSON:
{
    "required_skills": [],
    "preferred_skills": [],
    "education": "",
    "experience_years": 0,
    "certifications": [],
    "special_requirements": [],
    "application_tips": []
}"""

        response = await self._call_llm(system_prompt, f"Job Description:\n{job_description}")
        try:
            start = response.find("{")
            end = response.rfind("}") + 1
            if start >= 0 and end > start:
                return json.loads(response[start:end])
        except (json.JSONDecodeError, ValueError):
            pass
        return {"raw_analysis": response}

    async def smart_match_jobs(self, user, jobs_data: list[dict]) -> list[dict]:
        cv_text = self._read_cv(user.cv_path) if user.cv_path else ""
        profile_summary = f"""
Name: {user.full_name}
Skills: {user.skills or 'Not specified'}
Experience: {user.experience or 'Not specified'}
Education: {user.education or 'Not specified'}
Certifications: {user.certifications or 'Not specified'}
Languages: {user.languages or 'Not specified'}
Target roles: {user.target_job_titles or 'Not specified'}
CV content: {cv_text[:2000]}
""".strip()

        jobs_text = ""
        for i, j in enumerate(jobs_data):
            jobs_text += f"\n[JOB {i}] Title: {j.get('title','')} | Company: {j.get('company','')} | Description: {(j.get('description','') or '')[:300]}\n"

        system_prompt = """You are a job matching AI. Score how compatible each job is with this candidate's CV and profile.
For each job, give a score 0-100 and a one-line reason.
Return ONLY valid JSON array, no extra text:
[{"index": 0, "score": 85, "reason": "Strong match - 4/5 required skills present"}, ...]
Score guidelines:
- 90-100: Perfect match, candidate has all required skills and experience
- 70-89: Strong match, most skills align
- 50-69: Partial match, some relevant skills
- 30-49: Weak match, few overlapping skills
- 0-29: Not compatible"""

        user_prompt = f"""CANDIDATE PROFILE:
{profile_summary}

JOBS TO SCORE:
{jobs_text}

Score each job's compatibility with this candidate. Return JSON array."""

        response = await self._call_llm(system_prompt, user_prompt)
        try:
            start = response.find("[")
            end = response.rfind("]") + 1
            if start >= 0 and end > start:
                return json.loads(response[start:end])
        except (json.JSONDecodeError, ValueError):
            pass
        return []
