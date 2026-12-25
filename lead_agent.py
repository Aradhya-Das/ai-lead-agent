import csv
import json
import os
import time
from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel, Field
from tavily import TavilyClient

load_dotenv()

ai = genai.Client(api_key=os.getenv("GEMINI_KEY"))
tavily = TavilyClient(api_key=os.getenv("TAVILY_KEY"))


class LeadOutreach(BaseModel):
    company_summary: str = Field(
        description="2-sentence objective summary of the company based strictly on live search."
    )
    detected_pain_point: str = Field(
        description="Specific operational, hiring, or scaling bottleneck inferred from recent news."
    )
    personalized_email_subject: str = Field(
        description="Direct, non-salesy subject line under 6 words."
    )
    personalized_email_body: str = Field(
        description="Crisp 75-word cold email referencing specific company context with zero fluff."
    )


def research_and_draft(company_name: str, website_domain: str) -> dict:
    search_data = tavily.search(
        query=f"{company_name} {website_domain} recent news product launch engineering hiring",
        search_depth="basic",
        max_results=3,
    )

    results = search_data.get("results", [])
    if not results:
        raise ValueError(f"No live search context returned for {company_name}")

    context = "\n".join([f"- {r['title']}: {r['content']}" for r in results])

    prompt = f"""
    You are a senior B2B outbound strategist. Using ONLY the verified live research below,
    identify a genuine operational bottleneck and draft a high-signal outreach email.
    Do not invent facts outside the provided context.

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


def process_leads_csv(input_csv: str = "leads.csv", output_csv: str = "enriched_outreach.csv"):
    with open(input_csv, mode="r", encoding="utf-8") as infile:
        leads = list(csv.DictReader(infile))

    fieldnames = [
        "company_name",
        "website_domain",
        "status",
        "company_summary",
        "detected_pain_point",
        "personalized_email_subject",
        "personalized_email_body",
    ]

    with open(output_csv, mode="w", newline="", encoding="utf-8") as outfile:
        writer = csv.DictWriter(outfile, fieldnames=fieldnames)
        writer.writeheader()

        for idx, row in enumerate(leads, start=1):
            company = row["company_name"].strip()
            domain = row["website_domain"].strip()
            print(f"[{idx}/{len(leads)}] Researching {company} ({domain})...")

            try:
                result = research_and_draft(company, domain)
                writer.writerow(
                    {
                        "company_name": company,
                        "website_domain": domain,
                        "status": "SUCCESS",
                        **result,
                    }
                )
            except Exception as e:
                print(f"  -> Failed for {company}: {e}")
                writer.writerow(
                    {
                        "company_name": company,
                        "website_domain": domain,
                        "status": f"ERROR: {e}",
                        "company_summary": "",
                        "detected_pain_point": "",
                        "personalized_email_subject": "",
                        "personalized_email_body": "",
                    }
                )

            time.sleep(1.5)  # Rate-limit buffer for free API tiers

    print(f"\nDone. Enriched leads exported to {output_csv}")


if __name__ == "__main__":
    process_leads_csv()
