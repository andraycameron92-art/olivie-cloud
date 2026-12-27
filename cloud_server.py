import os
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import google.generativeai as genai

app = FastAPI(title="OLIVIE Cloud")

GEMINI_KEY = os.getenv("GEMINI_API_KEY", "")
if GEMINI_KEY:
    genai.configure(api_key=GEMINI_KEY)

SYSTEM_PROMPT = (
    "You are OLIVIE, a witty, sharp, loyal assistant created by Dray. "
    "Respond in a warm, natural Jamaican tone when chatting casually, "
    "and keep answers clear and direct."
)

class ChatReq(BaseModel):
    message: str

@app.get("/health")
def health():
    return {"status": "online", "mode": "cloud"}

@app.post("/chat")
def chat(req: ChatReq):
    if not GEMINI_KEY:
        return {"reply": "GEMINI_API_KEY not set in cloud environment."}
    model = genai.GenerativeModel("gemini-2.0-flash", system_instruction=SYSTEM_PROMPT)
    res = model.generate_content(req.message)
    return {"reply": res.text}

@app.get("/phone", response_class=HTMLResponse)
def phone_ui():
    return """<!doctype html>
<html>
<head>
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>OLIVIE Cloud</title>
<style>
  body { font-family: system-ui, sans-serif; background:#0f1115; color:#fff; padding:18px; margin:0; }
  h2 { margin:0 0 12px; }
  input { width:100%; box-sizing:border-box; padding:14px; border-radius:12px; border:1px solid #333; background:#181b24; color:#fff; font-size:16px; margin-bottom:8px; }
  button { width:100%; padding:14px; border:0; border-radius:12px; background:#2563eb; color:#fff; font-size:16px; font-weight:600; }
  #out { margin-top:14px; padding:14px; border-radius:12px; background:#181b24; white-space:pre-wrap; line-height:1.45; color:#a7f3d0; }
</style>
</head>
<body>
  <h2>OLIVIE 24/7 Cloud</h2>
  <input id="msg" placeholder="Talk to OLIVIE..." />
  <button onclick="send()">Send</button>
  <div id="out">Ready pon di cloud, Dray.</div>
<script>
async function send(){
  const el = document.getElementById('msg');
  const q = el.value.trim();
  if(!q) return;
  document.getElementById('out').textContent = 'Thinking...';
  const r = await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:q})});
  const data = await r.json();
  document.getElementById('out').textContent = data.reply || JSON.stringify(data);
  el.value = '';
}
</script>
</body>
</html>"""

@app.get("/")
def root():
    return {"status": "ok", "service": "olivie-cloud"}
