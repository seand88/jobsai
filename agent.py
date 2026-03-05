import os
from enum import Enum
from pydantic import BaseModel, Field
from google import genai
from google.genai import types
from dotenv import load_dotenv
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

load_dotenv()

# Initialize the Gemini client
client = genai.Client()

class JobType(str, Enum):
    REMOTE = "remote"
    HYBRID = "hybrid"
    ONSITE = "onsite"

class JobClassification(BaseModel):
    job_type: JobType = Field(description="Classification of the job's location requirement.")
    confidence_score: float = Field(description="Confidence score between 0.0 and 1.0.")
    reasoning: str = Field(description="Brief explanation of why this classification was chosen based on the text.")
    summary: str = Field(description="A concise 2-sentence summary of the role. Do NOT copy the description verbatim.")
    cleaned_title: str = Field(description="A clean version of the job title (e.g., removing 'REMOTE' or emojis).")
    tags: list[str] = Field(description="List of 3-5 relevant skill tags (e.g., 'Python', 'React', 'DevOps').")
    salary_range: str = Field(description="Estimated salary range if found in text, otherwise 'Not specified'.")

@retry(
    stop=stop_after_attempt(5),
    wait=wait_exponential(multiplier=2, min=10, max=120),
)
def classify_and_summarize_job(title: str, description: str) -> JobClassification:
    """
    Uses Gemini to classify, clean, and summarize a job posting.
    Includes automatic retries for rate limits.
    """
    # Truncate description to ~2000 characters to stay within TPM free tier limits
    # and focus the AI on the most important early context.
    truncated_desc = description[:2000] if description else ""
    
    prompt = f"""
    Analyze the following job posting. 
    1. Determine if it is strictly remote, hybrid, or strictly on-site.
    2. Provide a clean version of the job title.
    3. Provide a concise 2-sentence summary of the role.
    4. Extract 3-5 technical skills or categories as tags.
    5. Find the salary range if explicitly mentioned.
    
    Job Title: {title}
    Job Description: {truncated_desc}
    """
    
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash', # Reverting to the model that confirmed a 20/day quota
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=JobClassification,
                temperature=0.1,
            ),
        )
        return JobClassification.model_validate_json(response.text)
    except Exception as e:
        # Check if it's a rate limit error to log it specifically
        if "429" in str(e):
            print(f"  ⚠️ Rate limit hit. Retrying...")
        raise e

if __name__ == "__main__":
    # Test the agent
    sample_title = "🚀 Senior Python Engineer (100% REMOTE) 🚀"
    sample_desc = "We are TechFlow, a distributed team building fintech apps. We need a Python expert with 5 years experience. You can work from your pajamas in any timezone."
    
    result = classify_and_summarize_job(sample_title, sample_desc)
    print(result.model_dump_json(indent=2))