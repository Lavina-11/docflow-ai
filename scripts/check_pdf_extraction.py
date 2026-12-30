from google import genai
from google.genai import types

from src.config import(
    BASE_DIR,
    GEMINI_API_KEY,
    GEMINI_MODEL,
    validate_config
)

def main():
    validate_config()
    
    client =genai.Client(
        api_key=GEMINI_API_KEY
    )
    
    pdf_path=(
        BASE_DIR/"data"/"samples"/"combined_mismatch" / "invoice.pdf"
    )
    
    pdf_bytes=pdf_path.read_bytes()
    
    pdf_part=types.Part.from_bytes(
        data=pdf_bytes,
        mime_type="application/pdf"
    )
    
    prompt="""
    Analyze the attached invoice
    
    Extract the following information:
    - Invoice number
    - Supplier
    - Purchase order reference
    - Product
    - Billed quantity
    - Unit Price
    - Total invoice amount
    
    Extract only the information present in the document.
    Do not calculate or correct any values.
    """
    
    response=client.models.generate_content(
        model=GEMINI_MODEL,
        contents=[pdf_part,prompt]
    )
    
    print(response.text)
    
if __name__=="__main__":
    main()