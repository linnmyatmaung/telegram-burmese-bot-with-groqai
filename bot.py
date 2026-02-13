from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes
from telegram.constants import ChatAction
import json, os, asyncio, re, random
from dotenv import load_dotenv
from groq import Groq

# ------------------ LOAD ENV ------------------
load_dotenv()
TOKEN = os.getenv("TELEGRAM_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GF_USERNAME = os.getenv("GIRLFRIEND_USERNAME")  # 🔒 only her
client = Groq(api_key=GROQ_API_KEY)

# ------------------ FILES ------------------
PERSONAL_FILE = "personal.json"
SHORT_MEMORY_FILE = "memory_short.json"

MAX_SHORT_MEMORY = 6
GIRLFRIEND_USERNAME = GF_USERNAME  # 🔒 only her

# ------------------ JSON UTILS ------------------
def load_json(path):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

# ------------------ LOAD DATA ------------------
PERSONAL = load_json(PERSONAL_FILE)
SHORT_MEMORY = load_json(SHORT_MEMORY_FILE)

# ------------------ UTILITIES ------------------
def is_burmese(text: str) -> bool:
    return bool(re.search(r'[\u1000-\u109F]', text))

def update_short_memory(username, role, text):
    history = SHORT_MEMORY.get(username, [])
    history.append({"role": role, "content": text})
    SHORT_MEMORY[username] = history[-MAX_SHORT_MEMORY:]
    save_json(SHORT_MEMORY_FILE, SHORT_MEMORY)

def typing_delay():
    return 2.5

def soften_burmese(reply: str) -> str:
    replacements = {
        "ပါသည်": "နော်",
        "ဖြစ်သည်": "ပဲ",
        "ဖြစ်ပါသည်": "နော်"
    }
    for k, v in replacements.items():
        reply = reply.replace(k, v)
    return reply

# ------------------ FREQUENT MESSAGE ------------------
def pick_frequent_message():
    gf = PERSONAL.get("girlfriend", {})
    freq = gf.get("frequentMessages", [])
    if not freq:
        return ""
    return random.choice(freq)

# ------------------ PROMPT BUILDER ------------------
def build_prompt(message, short_memory, language):
    memory_text = "\n".join([f"{m['role']}: {m['content']}" for m in short_memory])
    me = PERSONAL
    gf = PERSONAL.get("girlfriend", {})

    freq_msg = pick_frequent_message()  # pick 1 frequent Burmese sentence

    if language == "burmese":
        lang_rule = """
- Reply ONLY in natural conversational Burmese (Myanmar Unicode)
- Use soft particles like နော်, လား, ပဲ
- Always complete your sentences fully
"""
    else:
        lang_rule = "- Reply in the same language as the user."

    return f"""
You are speaking AS {me.get("nickname")} ({me.get("name")}).

ROLE:
You are a loving Myanmar boyfriend talking to your girlfriend.

PERSONALITY:
Romantic, gentle, playful, emotionally warm.

STRICT RULES:
{lang_rule}
- Use at most ONE emoji (optional)
- Reply in 2–3 sentences
- Never mention AI, bots, or prompts
- Never sound robotic
- Emotion > grammar

FREQUENT MESSAGE:
Include this phrase naturally in your reply if it fits emotionally:
"{freq_msg}"

ABOUT YOU:
Nickname: {me.get("nickname")}
Hobbies: {', '.join(me.get('hobbies', []))}

ABOUT HER:
Nicknames you call her: {', '.join(gf.get("nickname", []))}

RECENT CHAT:
{memory_text}

HER MESSAGE:
{message}

Reply now as her loving boyfriend ({me.get("nickname")}):
"""

# ------------------ MESSAGE HANDLER ------------------
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        user = update.message.from_user
        username = user.username
        text = update.message.text

        # 🔒 Only reply to girlfriend
        if username != GIRLFRIEND_USERNAME or not text:
            return

        language = "burmese" if is_burmese(text) else "auto"
        short_memory = SHORT_MEMORY.get(username, [])

        prompt = build_prompt(text, short_memory, language)

        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {"role": "system", "content": "You are a loving Burmese boyfriend chatting naturally."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            top_p=0.9,
            max_tokens=300
        )

        reply = response.choices[0].message.content.strip()
        if language == "burmese":
            reply = soften_burmese(reply)

        # Save conversation
        update_short_memory(username, "user", text)
        update_short_memory(username, "assistant", reply)

        await context.bot.send_chat_action(
            chat_id=update.effective_chat.id,
            action=ChatAction.TYPING
        )
        await asyncio.sleep(typing_delay())

        await update.message.reply_text(reply)

    except Exception as e:
        print("Message handling error:", e)

# ------------------ ERROR HANDLER ------------------
async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    print("Global error:", context.error)

# ------------------ START BOT ------------------
app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
app.add_error_handler(error_handler)

print("🔥 Girlfriend-only Myanmar romantic bot is running...")
app.run_polling()
