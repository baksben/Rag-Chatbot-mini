#===========================
# Import libraries
#===========================
from langchain_openai import ChatOpenAI
from config import get_openai_api_key, LLM_MODEL_NAME

#===========================
# LLM
#===========================
def create_llm(temperature: float = 0, model: str = LLM_MODEL_NAME, streaming: bool = False):
    api_key = get_openai_api_key()
    return ChatOpenAI(
        openai_api_key=api_key,
        model_name=model,
        temperature=temperature,
        streaming=streaming
    )
