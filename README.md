# Voice AI Agent (Python + Vercel)

A browser-based voice assistant with FastAPI and OpenAI. Speech recognition and speech playback run in the browser, while Python calls the LLM. This is a turn-based voice assistant, not a low-latency realtime voice pipeline.

## Local setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY='your-key-here'
uvicorn main:app --reload
```

Open http://localhost:8000 and allow microphone access. SpeechRecognition is not supported in every browser. Text chat works without a microphone.

## Deploy to Vercel

1. Install Vercel CLI: `npm install -g vercel`
2. From this project directory run `vercel login` then `vercel`.
3. Set `OPENAI_API_KEY` in Vercel Project Settings > Environment Variables for Production (and Preview if needed). Optionally set `OPENAI_MODEL` (default: `gpt-4o-mini`).
4. Run `vercel --prod` to deploy with the environment variable.
5. Open the deployment URL and test `/health` and the voice UI.

Do not put your API key in the frontend. Add authentication and rate limiting before making the app public. API calls incur provider charges. Microphone access requires browser permission and HTTPS on deployed domains.



open api key
export OPENAI_API_KEY
