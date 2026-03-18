import os
import json
from google import genai
from pydantic import BaseModel, Field

class ExtractedInfo(BaseModel):
    client_name: str = Field(description="The formal name of the client")
    project_goal: str = Field(description="The main goal or objective of the project/offer")
    budget: str = Field(description="The total budget or cost mentioned, if any")
    timeline: str = Field(description="The timeline, schedule, or deadline mentioned")
    key_deliverables: list[str] = Field(description="A list of key deliverables or milestones")

class AggregatedInfo(BaseModel):
    project_summary: str = Field(description="A cohesive, synthesized summary of all work, goals, and scopes for this client based on the provided documents.")
    technologies_used: list[str] = Field(description="A list of specific technology stacks, software, or IT tools explicitly mentioned (e.g., React, Syslog, PowerBI, Azure).")

class LLMExtractor:
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in environment")
        
        self.client = genai.Client(api_key=api_key)
        self.model_id = "gemini-3.1-flash-lite-preview"
    def extract_information(self, raw_text: str) -> dict:
        """Uses Gemini to extract structured information from the raw text."""
        max_chars = 200000 
        if len(raw_text) > max_chars:
            print("Truncating text to fit context window...")
            raw_text = raw_text[:max_chars]

        prompt = (
            "You are an expert consulting analyst. Read the following document text "
            "and extract the key information requested in the schema. If a field is not "
            "found or not applicable, answer 'Not found' or leave the array empty.\n\n"
            f"DOCUMENT TEXT:\n{raw_text}"
        )

        try:
            response = self.client.models.generate_content(
                model=self.model_id,
                contents=prompt,
                config={
                    "response_mime_type": "application/json",
                    "response_schema": ExtractedInfo,
                    "temperature": 0.1
                }
            )
            return json.loads(response.text)
        except Exception as e:
            print(f"LLM Extraction failed: {e}")
            return {
                "client_name": "Error",
                "project_goal": "Error",
                "budget": "Error",
                "timeline": "Error",
                "key_deliverables": []
            }

    def aggregate_client_info(self, client_name: str, documents: list[dict]) -> dict:
        """Uses Gemini to synthesize a high-level summary and tech stack from all docs of a client."""
        # Compile a summary of all document insights for this client
        context_str = f"Client: {client_name}\n\nDocuments overview:\n"
        for doc in documents:
            info = doc.get('info', {})
            context_str += f"- Goal: {info.get('project_goal')}\n"
            context_str += f"- Deliverables: {', '.join(info.get('key_deliverables', []))}\n"

        if len(context_str) > 200000:
            context_str = context_str[:200000]

        prompt = (
            "You are an expert consulting analyst. I provide you with a synthesized overview "
            "of various project goals and deliverables for a specific client. "
            "Please generate a unified master Project Summary for this client bridging these points together, "
            "and meticulously list any programming languages, frameworks, IT tools, or SaaS platforms "
            "that are mentioned in the text.\n\n"
            f"OVERVIEW TEXT:\n{context_str}"
        )

        try:
            response = self.client.models.generate_content(
                model=self.model_id,
                contents=prompt,
                config={
                    "response_mime_type": "application/json",
                    "response_schema": AggregatedInfo,
                    "temperature": 0.2
                }
            )
            return json.loads(response.text)
        except Exception as e:
            print(f"LLM Aggregation failed for {client_name}: {e}")
            return {
                "project_summary": "Error running aggregation",
                "technologies_used": []
            }
