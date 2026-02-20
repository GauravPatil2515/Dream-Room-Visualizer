# Dream Room Visualizer

Enter your room size and a style to visualize a 3D-style decorated room.

## Demo

[Live Demo](https://your-app-name.onrender.com)

## Deploy on Render

1. Push this repo to GitHub
2. Go to [Render](https://render.com) → New → Web Service
3. Connect your GitHub repo
4. Set the following:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn app:app --host 0.0.0.0 --port $PORT`
   - **Environment:** Python 3
5. Add environment variables (optional, for AI-powered responses):
   - `GROQ_API_KEY` — from https://console.groq.com
   - `OPENROUTER_API_KEY` — from https://openrouter.ai
6. Click Deploy

## Environment Variables

| Variable | Required | Description |
|---|---|---|
| `PORT` | Auto-set by Render | Server port |
| `GROQ_API_KEY` | Optional | Enables Groq LLM responses |
| `OPENROUTER_API_KEY` | Optional | Fallback LLM via OpenRouter |

If no API keys are set, the app uses built-in deterministic room visualization.

## Run Locally

```bash
pip install -r requirements.txt
python app.py
```

Open http://localhost:8000 in your browser.

## API

**POST /solve**

Request:
```json
{"data": "12x14 cyberpunk"}
```

Response:
```json
{"output": "🏠 DREAM ROOM VISUALIZER — CYBERPUNK STYLE\n..."}
```

## Files

- `app.py` — FastAPI backend
- `index.html` — Frontend
- `requirements.txt` — Dependencies
- `README.md` — This file
