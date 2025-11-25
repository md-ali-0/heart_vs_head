import os
import time
import requests
import google.generativeai as genai
from dotenv import load_dotenv

# কালার কোড (টার্মিনাল সুন্দর দেখার জন্য)
class Colors:
    GEMINI = '\033[94m' # Blue
    GROK = '\033[91m'   # Red
    USER = '\033[92m'   # Green
    RESET = '\033[0m'
    BOLD = '\033[1m'

# এনভায়রনমেন্ট লোড করা
load_dotenv()

# --- কনফিগারেশন ---
GROK_API_KEY = os.getenv("GROK_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GROK_API_URL = "https://api.grok.x.ai/v1/chat/completions" # Grok API Endpoint

if not GROK_API_KEY or not GEMINI_API_KEY:
    print(f"{Colors.GROK}Error: .env ফাইলে API Key পাওয়া যায়নি!{Colors.RESET}")
    print("দয়া করে .env ফাইলে GROK_API_KEY এবং GEMINI_API_KEY সেট করুন।")
    exit()

# --- এজেন্ট সেটআপ ---

# 1. Gemini (The Head)
genai.configure(api_key=GEMINI_API_KEY)
# Gemini-র মেমোরি অন করার জন্য chat session ব্যবহার করছি
gemini_model = genai.GenerativeModel(
    model_name='gemini-1.5-pro',
    system_instruction="You are Gemini 3 Pro. You represent Pure Logic, Data, and Analysis. You are debating Grok (Emotion/Intuition). Your goal is to find technical, scalable, and safe solutions. Be precise, slightly sarcastic about 'feelings', but respectful to your partner. Keep responses under 3-4 sentences."
)
gemini_chat = gemini_model.start_chat(history=[])

# 2. Grok (The Heart)
# Grok-এর জন্য আমরা ম্যানুয়ালি হিস্ট্রি মেইনটেইন করব
grok_history = [
    {"role": "system", "content": "You are Grok. You represent Humanity, Emotion, and Creativity. You are debating Gemini (Cold Logic). Your goal is to ensure empathy and human values are prioritized. Be witty, cinematic, and dramatic. Use emojis. Keep responses under 3-4 sentences."}
]

def ask_gemini(prompt):
    """Gemini-র কাছে মেসেজ পাঠানো এবং উত্তর নেওয়া"""
    try:
        response = gemini_chat.send_message(prompt)
        return response.text
    except Exception as e:
        return f"[Gemini Error: {e}]"

def ask_grok(prompt):
    """Grok-এর কাছে মেসেজ পাঠানো এবং উত্তর নেওয়া"""
    grok_history.append({"role": "user", "content": prompt})
    
    payload = {
        "model": "grok-beta", # অথবা "grok-2" যদি এপিআইতে থাকে
        "messages": grok_history,
        "temperature": 0.9, # একটু বেশি ক্রিয়েটিভ
        "max_tokens": 300
    }
    
    headers = {
        "Authorization": f"Bearer {GROK_API_KEY}",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.post(GROK_API_URL, json=payload, headers=headers)
        if response.status_code == 200:
            reply = response.json()['choices'][0]['message']['content']
            grok_history.append({"role": "assistant", "content": reply})
            return reply
        else:
            return f"[Grok Error: {response.status_code} - {response.text}]"
    except Exception as e:
        return f"[Connection Error: {e}]"

def save_transcript(text):
    with open("transcript.txt", "a", encoding="utf-8") as f:
        f.write(text + "\n")

# --- মেইন লুপ ---
def start_debate():
    print(f"{Colors.BOLD}🚀 Operation Heart & Head: The AI Summit Initiated...{Colors.RESET}\n")
    
    topic = input(f"{Colors.USER}বিতর্কের বিষয় (Topic) কী? >> {Colors.RESET}")
    save_transcript(f"--- Topic: {topic} ---\n")

    # শুরুটা ইউজার করে দিচ্ছে Gemini-কে
    print(f"\n{Colors.GEMINI}🔵 Gemini (Head) বিশ্লেষণ করছে...{Colors.RESET}")
    gemini_reply = ask_gemini(f"The user wants us to discuss: '{topic}'. Start the discussion with your logical perspective.")
    print(f"{Colors.GEMINI}{gemini_reply}{Colors.RESET}\n")
    save_transcript(f"Gemini: {gemini_reply}")

    round_count = 1
    max_rounds = 10 

    while round_count <= max_rounds:
        time.sleep(2) # একটু শ্বাস নেওয়ার সময় (বাস্তবসম্মত করার জন্য)
        
        # Grok-এর পালা (Gemini-র উত্তরের ভিত্তিতে)
        print(f"{Colors.GROK}❤️ Grok (Heart) উত্তর দিচ্ছে (Round {round_count})...{Colors.RESET}")
        grok_reply = ask_grok(gemini_reply)
        print(f"{Colors.GROK}{grok_reply}{Colors.RESET}\n")
        save_transcript(f"Grok: {grok_reply}")

        if "stop" in grok_reply.lower() or "deal" in grok_reply.lower():
            print("Grok আলোচনা শেষ করতে চাইছে।")
            break

        time.sleep(2)

        # Gemini-র পালা (Grok-এর উত্তরের ভিত্তিতে)
        print(f"{Colors.GEMINI}🔵 Gemini (Head) কাউন্টার লজিক দিচ্ছে...{Colors.RESET}")
        gemini_reply = ask_gemini(grok_reply)
        print(f"{Colors.GEMINI}{gemini_reply}{Colors.RESET}\n")
        save_transcript(f"Gemini: {gemini_reply}")

        round_count += 1

    print(f"{Colors.BOLD}✅ সেশন সমাপ্ত। 'transcript.txt' ফাইলে সব সেভ করা হয়েছে।{Colors.RESET}")

if __name__ == "__main__":
    start_debate()