from google import genai

from src.config import(
    GEMINI_API_KEY,
    GEMINI_MODEL,
    validate_config
)

def main():
    validate_config()
    
    client=genai.Client(
        api_key=GEMINI_API_KEY
    )
    
    response=client.models.generate_content(
        model=GEMINI_MODEL,
        contents="Reply with: DocFlow AI set up successful."
    )
    
    print(f"MODEL: {GEMINI_MODEL}")
    print(f"response: {response.text}")

if __name__ == "__main__":
    main()