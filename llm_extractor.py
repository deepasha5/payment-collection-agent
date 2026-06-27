import os
from google.genai import types
from pydantic import BaseModel , BeforeValidator
from typing import Optional , Annotated
from groq import Groq


def clean_numeric_string(v):
    """
    Strips all internal and external whitespace from numeric inputs.
    Converts empty strings to None.
    """
    if isinstance(v, str):
        cleaned = "".join(v.split())
        return cleaned if cleaned != "" else None
    return v


class ExtractedEntities(BaseModel):
    account_id: Optional[str] = None
    full_name: Optional[str] = None
    dob: Optional[str] = None
    pincode: Annotated[Optional[str], BeforeValidator(clean_numeric_string)] = None
    aadhaar_last4: Annotated[Optional[str], BeforeValidator(clean_numeric_string)] = None
    amount: Optional[float] = None
    card_number: Annotated[Optional[str], BeforeValidator(clean_numeric_string)] = None
    expiry: Optional[str] = None  
    cvv: Annotated[Optional[str], BeforeValidator(clean_numeric_string)] = None
    is_hostile: Optional[bool] = False
    wants_human_transfer: Optional[bool] = False
    # is_financial_hardship: Optional[bool] = False


def extract_entities(user_input: str) -> ExtractedEntities:
    """Uses Groq to parse messy text and return clean data variables."""
    
    try:
    
        # Make sure GROQ_API_KEY is in your environment variables)
        client = Groq()
        prompt = f"""
        You are a data extraction assistant for a banking agent. 
        Analyze the user's input and extract any relevant entities.
        Return the output strictly as a valid JSON object matching the requested schema fields.
        Do not guess or invent data. Only extract what is explicitly provided.
        
        Format Guidelines:
        - account_id:  Look for the letters "ACC", "acc", or "Acc" followed by digits. 
          CRITICAL: Always convert and standardize this field to UPPERCASE.
          CRITICAL SECURITY REJECTION RULE: Never extract a credit card number, CVV, or any long 12-16 digit payment card number as an account_id. If the user mentions a sequence of numbers without an explicit "acc"/"ACC" prefix, it belongs in card_number, NOT account_id.
        - dob: Convert dates to YYYY-MM-DD format if possible.
        - full_name: Look for the formal, registered, or complete name that is name and a surname .Copy EXACTLY as the user typed it — do NOT capitalize, title-case, or normalize. Ignore any nickname
        - aadhaar_last4: Extract exactly the last 4 numeric digits of the identification card if provided.Strip out all spaces.
        - pincode: Extract the postal pincode as a plain string of consecutive digits with NO spaces.
          If the user spells it out digit by digit,  concatenate all the digits into one string.
        - amount: Extract any target payment amount mentioned by the user as a clean numerical float value. 
            * If the user wants to clear their full or entire balance but does not say a specific number , do NOT invent a number—leave it strictly as null.
            * If the user does not mention anything related to payments or amounts at all in their message, leave this field strictly as null. Never return an empty string "" for this value.
        - card_number: Extract the full payment debit/credit card number string.
        - expiry: Extract the card expiration date (standardize to MM/YYYY format if possible).
        - cvv: Extract the 3 or 4 digit security code.
        - is_hostile: Set this field strictly to true if the user's intent is adversarial. 
          This includes explicitly refusing to make a payment, arguing about the validity of the bill, 
          using aggressive/hostile/threatening text tones, or expressing frustration/distrust (e.g., calling it a scam, fraud, fake, or threatening legal action). 
          Otherwise, default this field to false.
        - wants_human_transfer: Set this field strictly to true if the user is answering a prompt asking if they want 
          to be transferred to a live human/specialist/supervisor, and they are agreeing, consenting, or saying yes 
          (e.g., yes, yeah, yep, sure, ok, okay, do it, go ahead). 
        
          Default to false.
        # - is_financial_hardship: Set this field strictly to true if the user acknowledges the debt but explicitly states they are UNABLE to pay due to financial distress, hardship, job loss, medical expenses, or general lack of funds . 
        #   * CRITICAL: Only evaluate and flag this as true if current_state is 'AgentState.AWAITING_PAYMENT_DETAILS'.
        #   Default to false.
        
        User Input: "{user_input}"
        """

        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.0,
            response_format={"type": "json_object"} 
        )
        
        raw_json = completion.choices[0].message.content

        return ExtractedEntities.model_validate_json(raw_json)

    except Exception as e:
        print(f"{e}")
        
       
      