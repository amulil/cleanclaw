import asyncio, base64, json, os, re, sys
from datetime import datetime
from pathlib import Path
from openai import AsyncOpenAI

class MessageBus:
    def __init__(self): self.in_q, self.out_q = asyncio.Queue(), asyncio.Queue()
    async def send_in(self, msg): await self.in_q.put(msg)
    async def recv_in(self): return await self.in_q.get()
    async def send_out(self, msg): await self.out_q.put(msg)
    async def recv_out(self): return await self.out_q.get()

async def run_shell(command: str) -> str:
    print(f"\n[🛠️] Running: {command}")
    try:
        p = await asyncio.create_subprocess_shell(command, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
        out, err = await p.communicate()
        return (out.decode() + err.decode())[:2000] or "No output."
    except Exception as e: return f"Error: {e}"

TOOLS = [{"type": "function", "function": {"name": "execute_shell", "description": "Execute a shell command", "parameters": {"type": "object", "properties": {"command": {"type": "string", "description": "bash command to run"}}, "required": ["command"]}}}]

def _load_image_extra_body():
    custom = os.getenv("IMAGE_EXTRA_BODY_JSON", "").strip()
    if custom:
        try:
            body = json.loads(custom)
            if isinstance(body, dict): return body
        except Exception: pass
    return {"responseModalities": ["TEXT", "IMAGE"], "imageConfig": {"aspectRatio": os.getenv("IMAGE_ASPECT_RATIO", "1:1"), "imageSize": os.getenv("IMAGE_SIZE", "1K"), "imageOutputOptions": {"mimeType": os.getenv("IMAGE_MIME_TYPE", "image/png")}, "personGeneration": os.getenv("IMAGE_PERSON_GENERATION", "ALLOW_ALL")}}

def _save_base64_image(data: str, mime: str):
    ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(mime, "png")
    out_dir = Path(os.getenv("IMAGE_OUTPUT_DIR", "generated_images")); out_dir.mkdir(parents=True, exist_ok=True)
    file_path = out_dir / f"cleanclaw_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.{ext}"
    file_path.write_bytes(base64.b64decode(data)); return str(file_path.resolve())

def _guess_mime_from_bytes(raw: bytes):
    if raw.startswith(b"\x89PNG\r\n\x1a\n"): return "image/png"
    if raw.startswith(b"\xff\xd8\xff"): return "image/jpeg"
    if raw.startswith(b"RIFF") and raw[8:12] == b"WEBP": return "image/webp"
    return "image/png"

def _extract_base64_images_from_text(text: str):
    image_files, cleaned = [], text
    for m in list(re.finditer(r"data:(image\/[a-zA-Z0-9.+-]+);base64,([A-Za-z0-9+/=\s]+)", cleaned)):
        mime, b64 = m.group(1), re.sub(r"\s+", "", m.group(2))
        try: image_files.append(_save_base64_image(b64, mime)); cleaned = cleaned.replace(m.group(0), "", 1)
        except Exception: pass
    lines, keep, block = cleaned.splitlines(), [], []
    def flush_block():
        nonlocal block
        if not block: return
        cand = "".join(block)
        if len(cand) >= 700 and len(cand) % 4 == 0:
            try:
                raw = base64.b64decode(cand, validate=True)
                if len(raw) >= 256: image_files.append(_save_base64_image(cand, _guess_mime_from_bytes(raw))); block = []; return
            except Exception: pass
        keep.extend(block); block = []
    for ln in lines:
        s = ln.strip()
        if len(s) >= 60 and re.fullmatch(r"[A-Za-z0-9+/=]+", s): block.append(s)
        else: flush_block(); keep.append(ln)
    flush_block(); return "\n".join(keep), image_files

def _extract_text_and_images(msg):
    dump, texts, image_urls, image_files = msg.model_dump(exclude_none=True), [], [], []
    def save_b64(b64: str, mime: str):
        try: image_files.append(_save_base64_image(b64, mime))
        except Exception as e: texts.append(f"[Image decode error] {e}")
    def mime_of(part: dict, default="image/png"): return part.get("mime_type") or part.get("mimeType") or part.get("imageOutputOptions", {}).get("mimeType") or default
    def url_of(part: dict):
        url_obj = part.get("image_url")
        if isinstance(url_obj, dict) and url_obj.get("url"): return url_obj["url"]
        if part.get("url") and part.get("type", "") in ["image_url", "output_image"]: return part["url"]
        return None
    def handle_part(part):
        if not isinstance(part, dict): return
        ptype, text = part.get("type", ""), part.get("text") or part.get("content")
        if ptype in ["text", "output_text"] and text:
            cleaned, files = _extract_base64_images_from_text(str(text))
            if cleaned.strip(): texts.append(cleaned)
            image_files.extend(files)
        url = url_of(part)
        if url: image_urls.append(url)
        b64 = part.get("b64_json") or part.get("image_base64")
        if b64: save_b64(b64, mime_of(part))
    content = dump.get("content")
    if isinstance(content, str):
        cleaned, files = _extract_base64_images_from_text(content)
        if cleaned.strip(): texts.append(cleaned)
        image_files.extend(files)
    elif isinstance(content, list):
        for part in content: handle_part(part)
    images = dump.get("images")
    if isinstance(images, list):
        for img in images:
            if not isinstance(img, dict): continue
            if img.get("url"): image_urls.append(img["url"])
            if img.get("b64_json"): save_b64(img["b64_json"], mime_of(img))
    lines = (["\n".join(texts).strip()] if texts else []) + [f"[Image URL] {u}" for u in image_urls] + [f"[Image File] {p}" for p in image_files]
    return "\n".join([x for x in lines if x]).strip() or ""

async def agent_loop(bus, client, text_model, image_model, disable_tools):
    history = [{"role": "system", "content": "You are CleanClaw, a helpful AI assistant. Use tools when needed."}]
    while True:
        user_msg = await bus.recv_in(); image_mode = user_msg.strip().startswith("/img ")
        prompt = user_msg.strip()[5:].strip() if image_mode else user_msg
        if image_mode and not prompt: await bus.send_out("请在 /img 后输入提示词，例如：/img 生成一张极简科技风 logo"); continue
        history.append({"role": "user", "content": prompt})
        while True:
            kwargs = {"model": image_model if image_mode else text_model, "messages": history, "temperature": 0.7, **({} if disable_tools else {"tools": TOOLS})}
            if image_mode: kwargs["extra_body"] = _load_image_extra_body()
            try: resp = await client.chat.completions.create(**kwargs)
            except Exception as e: await bus.send_out(f"API Error: {e}"); break
            msg = resp.choices[0].message
            if msg.tool_calls:
                history.append(msg.model_dump(exclude_none=True))
                for tc in msg.tool_calls:
                    name, args = tc.function.name, json.loads(tc.function.arguments)
                    result = await run_shell(**args) if name == "execute_shell" else "Tool not found"
                    history.append({"role": "tool", "tool_call_id": tc.id, "name": name, "content": result})
                continue
            reply = _extract_text_and_images(msg)
            history.append({"role": "assistant", "content": reply or (msg.content or "")})
            await bus.send_out(reply or ""); break

async def cli(bus):
    print("🐈 CleanClaw (type 'exit' to quit, use '/img 提示词' to generate image)")
    while True:
        user_in = await asyncio.to_thread(input, "\n👤 You: ")
        if user_in.strip().lower() in ["exit", "quit"]: print("Bye!"); os._exit(0)
        if not user_in.strip(): continue
        await bus.send_in(user_in); print(f"\n🤖 CleanClaw:\n{await bus.recv_out()}")

async def main():
    api_key = os.getenv("OPENAI_API_KEY") or ("dummy" if os.getenv("OPENAI_BASE_URL") else None)
    if not api_key: print("❌ Set OPENAI_API_KEY env var"); sys.exit(1)
    bus = MessageBus()
    client = AsyncOpenAI(api_key=api_key, base_url=os.getenv("OPENAI_BASE_URL"))
    default_model = os.getenv("MODEL", "gpt-4o-mini")
    await asyncio.gather(agent_loop(bus, client, os.getenv("TEXT_MODEL", default_model), os.getenv("IMAGE_MODEL", os.getenv("TEXT_MODEL", default_model)), os.getenv("DISABLE_TOOLS", "").lower() in ["true", "1"]), cli(bus))

if __name__ == "__main__":
    try: asyncio.run(main())
    except KeyboardInterrupt: print("\nBye!"); sys.exit(0)
