import os
import ssl
import certifi
import logging
from pathlib import Path

# Fix SSL certificate verification on macOS with framework Python installs
os.environ.setdefault('SSL_CERT_FILE', certifi.where())
os.environ.setdefault('REQUESTS_CA_BUNDLE', certifi.where())

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from openai import AsyncOpenAI
from dotenv import load_dotenv

# Load .env file so OPENAI_API_KEY is available via os.getenv
load_dotenv()

print("API key configured:", bool(os.getenv("OPENAI_API_KEY")))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Build a persistent AsyncOpenAI client with certifi SSL so macOS cert-store issues are bypassed
_ssl_ctx = ssl.create_default_context(cafile=certifi.where())
_http_client = httpx.AsyncClient(verify=_ssl_ctx)
_openai_client = AsyncOpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    http_client=_http_client,
    timeout=25,
)

app = FastAPI(title='Voice AI Agent')

class Message(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    history: list[Message] = Field(default_factory=list, max_length=20)

@app.get('/', response_class=HTMLResponse)
async def home():
    return Path(__file__).with_name('index.html').read_text(encoding='utf-8')

@app.get('/health')
async def health():
    return {'status': 'ok'}

@app.post('/api/chat')
async def chat(body: ChatRequest):
    if not os.getenv('OPENAI_API_KEY'):
        raise HTTPException(503, 'OPENAI_API_KEY is not configured')
    messages = [{'role': 'system', 'content': 'You are a helpful voice assistant. Answer conversationally and concisely. Never claim to have performed actions you cannot perform.'}]
    messages.extend({'role': m.role, 'content': m.content[:4000]} for m in body.history if m.role in ('user', 'assistant'))
    messages.append({'role': 'user', 'content': body.message})
    try:
        result = await _openai_client.chat.completions.create(
            model=os.getenv('OPENAI_MODEL', 'gpt-4o-mini'),
            messages=messages,
            max_tokens=350,
        )
        return {'reply': result.choices[0].message.content or 'I could not generate a response.'}
    except Exception as e:
        logger.error("OpenAI request failed: %s", e, exc_info=True)
        raise HTTPException(502, f'AI provider request failed: {e}')
