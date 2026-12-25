import os
import json
from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel, Field
from tavily import TavilyClient

load_dotenv()

ai = genai.Client(api_key=os.getenv("GEMINI_KEY"))
tavily = TavilyClient(api_key=os.getenv("TAVILY_KEY"))

class LeadOutreach(BaseModel):
    company_summary: str = Field(description="2-sentence summary of what the company does based on live search.")
    detected_pain_point: str = Field(description="Specific operational or growth bottleneck inferred from recent news/site.")
    personalized_email_subject: str = Field(description="Short, non-salesy subject line under 6 words.")
    personalized_email_body: str = Field(description="Crisp 75-word cold email referencing specific company context.")

def research_and_draft(company_name: str, website_domain: str):
    search_data = tavily.search(
        query=f"{company_name} {website_domain} recent news product launch hiring",
        search_depth="basic",
        max_results=3
    )
    
    context = "\n".join([f"- {r['title']}: {r['content']}" for r in search_data["results"]])

    prompt = f"""
    You are an elite B2B outbound strategist. Using ONLY the live research below, 
    identify a genuine business pain point and write a hyper-personalized outreach email.
    
    Company: {company_name} ({website_domain})
    Live Research:
    {context}
    """

    response = ai.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_schema": LeadOutreach,
        },
    )
    return json.loads(response.text)

result = research_and_draft("PostHog", "posthog.com")
print(json.dumps(result, indent=2))
