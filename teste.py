import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

cliente = OpenAI(
    base_url=os.getenv("NVIDIA_BASE_URL"),
    api_key=os.getenv("NVIDIA_API_KEY"),
)

resposta = cliente.chat.completions.create(
    model=os.getenv("MODEL_NAME"),
    messages=[
        {"role": "user", "content": "Explique em duas frases o que é fotossíntese."}
    ],
    temperature=0.3,
    max_tokens=200,
)

print(resposta)
print("-----")
print(resposta.choices[0].message.content)