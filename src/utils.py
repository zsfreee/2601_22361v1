import os
from dotenv import load_dotenv

def load_environment():
    """Загрузка переменных окружения."""
    load_dotenv()
    
def get_openai_api_key():
    """Получение API ключа OpenAI."""
    return os.getenv("OPENAI_API_KEY")
