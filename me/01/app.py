import os

from langchain_ollama import ChatOllama

model = os.getenv("OLLAMA_MODEL", "gemma4:latest")
base_url = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")

# Chat model (recommended)
llm = ChatOllama(model=model, base_url=base_url)
response = llm.invoke("Please briefly introduce yourself")
print(response.content)

# Traditional LLM (legacy interface)
from langchain_ollama import OllamaLLM

llm_legacy = OllamaLLM(model=model, base_url=base_url)
print(llm_legacy.invoke("The meaning of life is"))
