from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel
import os, re, random, httpx

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class Req(BaseModel):
    data: str

STYLES = {
    "cyberpunk": {
        "colors": ["neon purple", "electric blue", "hot pink", "chrome silver"],
        "materials": ["brushed steel", "LED panels", "holographic glass", "carbon fiber"],
        "furniture": ["floating desk with RGB underglow", "pod chair with built-in speakers", "modular smart shelving", "neon-framed mirror wall"],
        "lighting": ["strip LEDs along ceiling edges", "holographic projector lamp", "pulsing neon sign reading 'FUTURE'", "under-furniture cyan glow"],
        "extras": ["wall-mounted VR headset dock", "transparent OLED screen divider", "digital rain window projection", "motorized blackout blinds"]
    },
    "boho": {
        "colors": ["terracotta", "burnt orange", "sage green", "mustard yellow"],
        "materials": ["rattan", "macramé", "jute", "reclaimed wood"],
        "furniture": ["low-profile floor sofa with kilim cushions", "hanging rattan egg chair", "vintage wooden bookshelf", "hand-carved coffee table"],
        "lighting": ["woven pendant lamp", "fairy lights draped over canopy", "brass Moroccan lantern", "soy candle cluster on tray"],
        "extras": ["layered Persian rugs", "potted monstera and trailing pothos", "dreamcatcher above bed", "woven wall tapestry"]
    },
    "minimalist": {
        "colors": ["white", "light gray", "matte black", "natural oak"],
        "materials": ["concrete", "pale wood", "linen", "frosted glass"],
        "furniture": ["platform bed with hidden storage", "slim floating desk", "single statement armchair", "wall-mounted TV with no visible wires"],
        "lighting": ["recessed ceiling spots", "single arc floor lamp", "backlit floating shelf", "paper lantern pendant"],
        "extras": ["single large abstract print", "ceramic vase with dried pampas grass", "wireless charging pad on nightstand", "floor-to-ceiling sheer curtains"]
    },
    "industrial": {
        "colors": ["charcoal", "rust orange", "raw concrete gray", "dark walnut"],
        "materials": ["exposed brick", "iron pipes", "weathered wood", "riveted metal"],
        "furniture": ["leather chesterfield sofa", "reclaimed wood dining table", "metal bar cart", "factory-style rolling shelf"],
        "lighting": ["Edison bulb pendant cluster", "iron cage wall sconce", "adjustable swing-arm desk lamp", "vintage spotlight on tripod"],
        "extras": ["exposed ductwork ceiling", "metal gear wall clock", "old factory sign art", "concrete planter with succulents"]
    },
    "japanese": {
        "colors": ["soft white", "bamboo tan", "charcoal black", "moss green"],
        "materials": ["tatami", "shoji paper", "bamboo", "cedar wood"],
        "furniture": ["futon on low wooden frame", "floor cushion zabuton set", "tansu step chest", "chabudai low table"],
        "lighting": ["washi paper lantern", "stone basin candle holder", "slim wooden floor lamp", "natural light through shoji screens"],
        "extras": ["indoor zen rock garden tray", "bonsai tree on shelf", "hanging scroll calligraphy art", "wooden soaking tub visible through sliding door"]
    }
}

def parse_input(data):
    data = data.strip()
    if not data:
        return "10x12", "cyberpunk"
    size_match = re.search(r'(\d+)\s*[xX×]\s*(\d+)', data)
    size = f"{size_match.group(1)}x{size_match.group(2)}" if size_match else "10x12"
    words = re.sub(r'\d+\s*[xX×]\s*\d+', '', data).strip().lower()
    style = "cyberpunk"
    for s in STYLES:
        if s in words:
            style = s
            break
    if style == "cyberpunk" and words and words not in "cyberpunk":
        for s in STYLES:
            if words.startswith(s[:3]):
                style = s
                break
    return size, style

def local_visualize(size, style):
    w, h = size.split("x")
    s = STYLES.get(style, STYLES["cyberpunk"])
    c1, c2 = random.sample(s["colors"], 2)
    m1, m2 = random.sample(s["materials"], 2)
    f1, f2, f3 = random.sample(s["furniture"], 3) if len(s["furniture"]) >= 3 else (s["furniture"] + s["furniture"])[:3]
    l1, l2 = random.sample(s["lighting"], 2)
    e1, e2 = random.sample(s["extras"], 2)
    sqft = int(w) * int(h)
    return f"""🏠 DREAM ROOM VISUALIZER — {style.upper()} STYLE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📐 Room Dimensions: {w} ft × {h} ft ({sqft} sq ft)

🎨 COLOR PALETTE
  Primary: {c1}  |  Accent: {c2}

🧱 MATERIALS & TEXTURES
  Walls: {m1} finish
  Floor: {m2} surface

🪑 FURNITURE LAYOUT
  • {f1}
  • {f2}
  • {f3}

💡 LIGHTING DESIGN
  • {l1}
  • {l2}

✨ SIGNATURE DETAILS
  • {e1}
  • {e2}

📸 CAMERA ANGLE: Wide-angle shot from doorway entrance,
   {c1} tones dominating the foreground, {c2} accents
   catching light near the window wall. The {m1}
   textures create depth as your eye travels from the
   {f1} toward the back wall featuring {e1}.

🏷️ MOOD: {"High-tech sanctuary with electric energy" if style=="cyberpunk" else "Free-spirited eclectic warmth" if style=="boho" else "Clean calm with intentional emptiness" if style=="minimalist" else "Raw urban character with vintage soul" if style=="industrial" else "Tranquil harmony with nature"}"""

async def try_ai(size, style):
    prompt = f"Visualize a {size} ft room in {style} style. Describe it as a 3D render walkthrough: colors, furniture placement, lighting, textures, and mood. Be vivid and specific in under 200 words."
    groq_key = os.environ.get("GROQ_API_KEY")
    if groq_key:
        try:
            async with httpx.AsyncClient(timeout=8) as c:
                r = await c.post("https://api.groq.com/openai/v1/chat/completions",
                    headers={"Authorization": f"Bearer {groq_key}"},
                    json={"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": prompt}], "max_tokens": 300})
                if r.status_code == 200:
                    return f"🏠 DREAM ROOM — {style.upper()} ({size} ft)\n\n" + r.json()["choices"][0]["message"]["content"]
        except Exception:
            pass
    or_key = os.environ.get("OPENROUTER_API_KEY")
    if or_key:
        try:
            async with httpx.AsyncClient(timeout=8) as c:
                r = await c.post("https://openrouter.ai/api/v1/chat/completions",
                    headers={"Authorization": f"Bearer {or_key}"},
                    json={"model": "meta-llama/llama-3.3-70b-instruct:free", "messages": [{"role": "user", "content": prompt}], "max_tokens": 300})
                if r.status_code == 200:
                    return f"🏠 DREAM ROOM — {style.upper()} ({size} ft)\n\n" + r.json()["choices"][0]["message"]["content"]
        except Exception:
            pass
    return None

@app.post("/solve")
async def solve(req: Req):
    size, style = parse_input(req.data)
    ai = await try_ai(size, style)
    if ai:
        return {"output": ai}
    return {"output": local_visualize(size, style)}

@app.get("/")
async def index():
    with open("index.html") as f:
        return HTMLResponse(f.read())

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
