from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, ValidationError
from typing import Literal
import ollama

app = FastAPI()

class IncidentSummary(BaseModel):
    severity: Literal["Low", "Medium", "High"] = Field(description="The severity level of the incident.")
    summary: str = Field(description="A clean, one-sentence summary of what happened.")

@app.post("/analyze-incident")
async def analyze_incident(text_input: str):
    # We will give the AI up to 3 chances to get it right
    max_retries = 3
    current_retry = 0
    feedback_msg = ""

    while current_retry < max_retries:
        # Build a prompt that includes feedback if the AI messed up on a previous loop
        prompt = f"Analyze this corporate incident report: {text_input}"
        if feedback_msg:
            prompt += f"\n\nCRITICAL CORRECTION FOR YOUR PREVIOUS ATTEMPT:\n{feedback_msg}"

        try:
            response = ollama.chat(
                model='llama3.2',
                messages=[{'role': 'user', 'content': prompt}],
                format=IncidentSummary.model_json_schema()
            )
            
            # Read the AI response text
            ai_text = response['message']['content']
            
            # Step 1: Force Pydantic validation check
            cleaned_data = IncidentSummary.model_validate_json(ai_text)
            
            # Step 2: Custom validation check (Catching the AI under-reacting to a fire!)
            if "fire" in text_input.lower() or "overheated" in text_input.lower():
                if cleaned_data.severity == "Low":
                    # It failed our smart human check! Trigger a retry loop manually
                    raise ValueError("An incident mentioning fire or overheating cannot be classified as 'Low' severity.")

            # If it passes both checks, break out of the loop and return the data!
            return {
                "status": "Success",
                "attempts_needed": current_retry + 1,
                "ai_extracted_data": cleaned_data
            }

        except (ValidationError, ValueError) as e:
            current_retry += 1
            # Update our feedback message to feed into the next prompt run
            feedback_msg = f"Your last response failed validation check with error: {str(e)}. Please correct your logic and re-evaluate."
            print(f"⚠️ Attempt {current_retry} failed. Retrying... Error: {e}")

    # If it fails all 3 times, fail gracefully with an HTTP error message instead of crashing
    raise HTTPException(status_code=502, detail="The AI failed to generate valid structured data after multiple attempts.")