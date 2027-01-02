import os
import httpx
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel

app = FastAPI()

PC_URL = os.getenv("OLIVIE_PC_URL", "https://laptop-goj1mb0k.tail3d70cc.ts.net").rstrip("/")

class AskRequest(BaseModel):
    text: str

HTML_UI = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<title>O.L.I.V.I.E.</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background: #0a0c12; color: #eef2ff; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    height: 100vh; display: flex; flex-direction: column; align-items: center; justify-content: space-between;
    padding: 40px 24px 50px; overflow: hidden; position: relative;
  }

  /* Bulletproof Animated Edge Lighting (Mobile-Safe) */
  #edgeGlow {
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: 9999;
    opacity: 0;
    transition: opacity 0.3s ease;
    overflow: hidden;
  }
  #edgeGlow::before {
    content: "";
    position: absolute;
    inset: -40%;
    background: conic-gradient(
      from 0deg,
      #22d3ee,
      #6366f1,
      #ec4899,
      #a855f7,
      #22d3ee
    );
    animation: edgeSpin 3.5s linear infinite;
    -webkit-mask: radial-gradient(farthest-side, transparent calc(100% - 26px), #000 calc(100% - 6px));
            mask: radial-gradient(farthest-side, transparent calc(100% - 26px), #000 calc(100% - 6px));
  }
  #edgeGlow::after {
    content: "";
    position: absolute;
    inset: 0;
    pointer-events: none;
    box-shadow:
      inset 0 0 24px rgba(34, 211, 238, 0.75),
      inset 0 0 56px rgba(168, 85, 247, 0.55);
  }
  @keyframes edgeSpin {
    to { transform: rotate(360deg); }
  }
  #edgeGlow.preview,
  #edgeGlow.listening,
  #edgeGlow.thinking,
  #edgeGlow.speaking {
    opacity: 1;
  }
  #edgeGlow.listening::before { animation-duration: 4s; filter: saturate(1.25); }
  #edgeGlow.thinking::before  { animation-duration: 1.8s; filter: hue-rotate(45deg) saturate(1.4); }
  #edgeGlow.speaking::before  { animation-duration: 2.6s; filter: hue-rotate(-30deg) saturate(1.35); }
  .top { text-align: center; z-index: 1; }
  h1 { font-size: 1.3rem; letter-spacing: 0.25em; color: #818cf8; }
  #status { margin-top: 8px; font-size: 0.9rem; color: #94a3b8; min-height: 1.2em; }
  #transcript {
    width: 100%; max-width: 420px; text-align: center; font-size: 1.15rem; line-height: 1.5;
    color: #e2e8f0; min-height: 80px; padding: 0 12px; z-index: 1;
  }
  .orb-wrap { position: relative; display: flex; align-items: center; justify-content: center; z-index: 1; }
  #micBtn {
    width: 130px; height: 130px; border-radius: 50%; border: none; cursor: pointer;
    background: radial-gradient(circle at 30% 30%, #6366f1, #312e81);
    box-shadow: 0 0 35px rgba(99, 102, 241, 0.5);
    color: white; font-size: 2.5rem; transition: transform 0.2s, box-shadow 0.2s;
  }
  #micBtn.listening {
    background: radial-gradient(circle at 30% 30%, #22d3ee, #0284c7);
    box-shadow: 0 0 55px rgba(34, 211, 238, 0.85);
    transform: scale(1.08);
    animation: pulse 1.2s infinite;
  }
  @keyframes pulse {
    0%, 100% { box-shadow: 0 0 35px rgba(34, 211, 238, 0.6); }
    50% { box-shadow: 0 0 70px rgba(34, 211, 238, 1); }
  }
  .hint { font-size: 0.8rem; color: #64748b; text-align: center; z-index: 1; }
</style>
</head>
<body>
  <div id="edgeGlow"></div>

  <div class="top">
    <h1>O.L.I.V.I.E.</h1>
    <div id="status">Tap orb to speak</div>
  </div>

  <div id="transcript">Ready when you are, Dray.</div>

  <div class="orb-wrap">
    <button id="micBtn" aria-label="Talk to OLIVIE">&#127908;</button>
  </div>

  <div class="hint">Connected to your PC via Tailscale Funnel</div>

<script>
  const btn = document.getElementById("micBtn");
  const statusEl = document.getElementById("status");
  const transcriptEl = document.getElementById("transcript");
  const edgeGlow = document.getElementById("edgeGlow");

  function setGlow(state) {
    edgeGlow.className = state || "";
  }

  const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
  let rec = null;
  let listening = false;
  let currentAudio = null;

  if (SpeechRec) {
    rec = new SpeechRec();
    rec.lang = "en-US";
    rec.interimResults = false;
    rec.maxAlternatives = 1;

    rec.onstart = () => {
      listening = true;
      btn.classList.add("listening");
      setGlow("listening");
      statusEl.textContent = "Listening...";
    };

    rec.onresult = async (e) => {
      const text = e.results[0][0].transcript;
      transcriptEl.textContent = `"${text}"`;
      statusEl.textContent = "Thinking...";
      setGlow("thinking");
      try {
        const res = await fetch("/ask", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ text })
        });
        const data = await res.json();
        const reply = data.reply || "Got it.";
        transcriptEl.textContent = reply;
        statusEl.textContent = "Speaking...";
        setGlow("speaking");
        if (data.audio_url) {
          playAudio(data.audio_url, reply);
        } else {
          speakFallback(reply);
        }
      } catch (err) {
        statusEl.textContent = "Connection error";
        transcriptEl.textContent = "Couldn't reach your PC.";
        setGlow("");
      }
    };

    rec.onerror = (e) => {
      statusEl.textContent = "Mic error: " + e.error;
      setGlow("");
    };

    rec.onend = () => {
      listening = false;
      btn.classList.remove("listening");
      if (statusEl.textContent === "Listening...") {
        statusEl.textContent = "Tap orb to speak";
        setGlow("");
      }
    };
  } else {
    statusEl.textContent = "Voice not supported in this browser";
  }

  function playAudio(url, fallbackText) {
    if (currentAudio) { currentAudio.pause(); }
    currentAudio = new Audio(url);
    currentAudio.onended = () => {
      statusEl.textContent = "Tap orb to speak";
      setGlow("");
    };
    currentAudio.onerror = () => { speakFallback(fallbackText); };
    currentAudio.play().catch(() => speakFallback(fallbackText));
  }

  function speakFallback(text) {
    if (!("speechSynthesis" in window)) {
      statusEl.textContent = "Tap orb to speak";
      setGlow("");
      return;
    }
    window.speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(text);
    const voices = window.speechSynthesis.getVoices();
    const preferred =
      voices.find(v => v.lang === "en-GB" && /female|serena|martha|kate|libby|sonia/i.test(v.name)) ||
      voices.find(v => v.lang === "en-GB") ||
      voices.find(v => /en/i.test(v.lang));
    if (preferred) u.voice = preferred;
    u.onend = () => {
      statusEl.textContent = "Tap orb to speak";
      setGlow("");
    };
    window.speechSynthesis.speak(u);
  }

  btn.addEventListener("click", () => {
    if (!rec) return;
    if (listening) { rec.stop(); } else { rec.start(); }
  });
  document.querySelector(".top").addEventListener("dblclick", () => {
    edgeGlow.classList.toggle("preview");
    statusEl.textContent = edgeGlow.classList.contains("preview") ? "Edge preview ON" : "Tap orb to speak";
  });
</script>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
def root():
    return HTMLResponse(HTML_UI, headers={"Cache-Control": "no-store, max-age=0"})

@app.get("/health")
def health():
    return JSONResponse({"status": "ok", "service": "olivie-cloud", "pc_url": PC_URL})

@app.post("/ask")
async def ask(req: AskRequest):
    try:
        async with httpx.AsyncClient(timeout=45.0) as client:
            r = await client.post(f"{PC_URL}/chat", json={"message": req.text})
            r.raise_for_status()
            data = r.json()
            reply = data.get("reply", "Got it.")
            if isinstance(reply, dict):
                action = data.get("action", "action")
                if reply.get("ok"):
                    reply = f"Done, executed {action}."
                else:
                    reply = f"Couldn't run {action}: {reply}"
            return JSONResponse({"reply": str(reply), "audio_url": data.get("audio_url")})
    except Exception as e:
        return JSONResponse(
            {"reply": f"I couldn't reach your PC right now ({e}). Make sure OLIVIE is running on port 8001."},
            status_code=200,
        )

