# backend/ai_service.py
import google.generativeai as genai
import os
from dotenv import load_dotenv
from i18n import get_message

load_dotenv()

# Gemini Configuration
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Model settings
generation_config = {
    "temperature": 0.7,
    "top_p": 0.95,
    "top_k": 64,
    "max_output_tokens": 2048,
    "response_mime_type": "text/plain",
}

safety_settings = [
    {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
    {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
]

model = genai.GenerativeModel(
    model_name="gemini-1.5-flash",
    generation_config=generation_config,
    safety_settings=safety_settings,
)

def get_car_recommendation(budget, currency='TRY', language='tr'):
    """
    Kullanıcının bütçesine göre araç önerisi üretir.
    """
    prompt = get_message(
        'ai_recommendation_prompt', 
        lang_code=language, 
        budget=budget, 
        currency=currency,
        language='Turkish' if language.startswith('tr') else 'English'
    )
    
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        print(f"AI Error: {e}")
        return None

def get_car_valuation_from_image(image_bytes, mime_type, language='tr'):
    """
    Aracın fotoğrafından marka, model ve tahmini fiyat bilgisi üretir.
    """
    prompt = get_message(
        'ai_valuation_prompt', 
        lang_code=language, 
        language='Turkish' if language.startswith('tr') else 'English'
    )
    
    try:
        response = model.generate_content([
            prompt,
            {
                "mime_type": mime_type,
                "data": image_bytes
            }
        ])
        return response.text
    except Exception as e:
        print(f"AI Image Error: {e}")
        return None
