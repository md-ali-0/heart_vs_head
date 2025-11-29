import os
import time
import requests
import google.generativeai as genai
from dotenv import load_dotenv

# কালার কোড (টার্মিনাল সুন্দর দেখার জন্য)
class Colors:
    GEMINI = '\033[94m' # Blue
    GROK = '\033[91m'   # Red (Grok/OpenRouter Model)
    USER = '\033[92m'   # Green
    RESET = '\033[0m'
    BOLD = '\033[1m'

# এনভায়রনমেন্ট লোড করা
load_dotenv()

# --- কনফিগারেশন ---
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# OpenRouter API URL
OPENROUTER_API_URL = "https://openrouter.ai/api/v1/chat/completions"

# --- মডেল সিলেকশন (গুরুত্বপূর্ণ) ---
# যদি রিয়েল Grok ব্যবহার করতে চান (টাকা লাগবে): "x-ai/grok-2"
# যদি ফ্রি মডেল ব্যবহার করতে চান: "x-ai/grok-4.1-fast:free" বা "google/gemma-2-9b-it:free"
# আমি ডিফল্ট হিসেবে একটি ফ্রি মডেল দিচ্ছি যা Grok এর মতো অভিনয় করবে।
OPENROUTER_MODEL = "x-ai/grok-4.1-fast:free" 

if not OPENROUTER_API_KEY or not GEMINI_API_KEY:
    print(f"{Colors.GROK}Error: .env ফাইলে API Key পাওয়া যায়নি!{Colors.RESET}")
    print("দয়া করে .env ফাইলে OPENROUTER_API_KEY এবং GEMINI_API_KEY সেট করুন।")
    exit()

# --- এজেন্ট ১: Gemini (The Head) ---
genai.configure(api_key=GEMINI_API_KEY)
gemini_model = genai.GenerativeModel(
    model_name='gemini-1.5-flash', # Flash ফাস্ট এবং ফ্রি টায়ারের জন্য ভালো
    system_instruction="You are Gemini. You represent Pure Logic, Data, and Analysis. You are debating an opponent who represents Emotion. Your goal is to find technical, scalable solutions. Be precise, slightly sarcastic about 'feelings', but respectful. Keep responses under 3 sentences."
)
gemini_chat = gemini_model.start_chat(history=[])

# --- এজেন্ট ২: OpenRouter Model (Acting as Grok - The Heart) ---
# OpenRouter এর জন্য হিস্ট্রি লিস্ট
openrouter_history = [
    {
        "role": "system", 
        "content": "You are Grok (represented by this AI). You represent Humanity, Emotion, and Creativity. You are debating Gemini (Cold Logic). Your goal is to ensure empathy and human values are prioritized. Be witty, cinematic, and dramatic. Use emojis. Keep responses under 3 sentences."
    }
]

def ask_gemini(prompt):
    """Gemini-র কাছে মেসেজ পাঠানো"""
    try:
        response = gemini_chat.send_message(prompt)
        return response.text
    except Exception as e:
        return f"[Gemini Error: {e}]"

def ask_openrouter(prompt):
    """OpenRouter API-তে মেসেজ পাঠানো"""
    # ইউজারের মেসেজ হিস্ট্রিতে যোগ করি
    openrouter_history.append({"role": "user", "content": prompt})
    
    payload = {
        "model": OPENROUTER_MODEL,
        "messages": openrouter_history,
        "temperature": 0.9, # ক্রিয়েটিভ রেসপন্স
        "max_tokens": 300,
        # OpenRouter স্পেসিফিক হেডার (অপশনাল কিন্তু ভালো)
        "provider": {
            "order": ["Hyperbolic", "Together"], # ফ্রি প্রোভাইডারদের প্রায়োরিটি
            "allow_fallbacks": True
        }
    }
    
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "HTTP-Referer": "http://localhost:3000", # আপনার অ্যাপের URL (অপশনাল)
        "X-Title": "AI Debate Script", # অ্যাপের নাম (অপশনাল)
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.post(OPENROUTER_API_URL, json=payload, headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            # রেসপন্স এক্সট্রাক্ট করা
            if 'choices' in data and len(data['choices']) > 0:
                reply = data['choices'][0]['message']['content']
                # এসিস্ট্যান্টের রিপ্লাই হিস্ট্রিতে যোগ করি
                openrouter_history.append({"role": "assistant", "content": reply})
                return reply
            else:
                return f"[OpenRouter Error: Empty Response]"
        else:
            return f"[OpenRouter Error: {response.status_code} - {response.text}]"
    except Exception as e:
        return f"[Connection Error: {e}]"

def save_transcript(text):
    with open("debate_transcript.txt", "a", encoding="utf-8") as f:
        f.write(text + "\n")

# --- মেইন লুপ ---
def start_debate():
    print(f"{Colors.BOLD}🚀 OpenRouter & Gemini: The AI Summit Initiated...{Colors.RESET}")
    print(f"Using OpenRouter Model: {Colors.GROK}{OPENROUTER_MODEL}{Colors.RESET}\n")
    
    topic = input(f"{Colors.USER}বিতর্কের বিষয় (Topic) কী? >> {Colors.RESET}")
    if not topic: topic = "AI vs Humanity"
    
    save_transcript(f"\n--- Topic: {topic} ---\n")

    # শুরুটা ইউজার করে দিচ্ছে Gemini-কে
    print(f"\n{Colors.GEMINI}🔵 Gemini (Head) বিশ্লেষণ করছে...{Colors.RESET}")
    gemini_reply = ask_gemini(f"The topic is: '{topic}'. Start the debate with a logical argument.")
    print(f"{Colors.GEMINI}{gemini_reply}{Colors.RESET}\n")
    save_transcript(f"Gemini: {gemini_reply}")

    round_count = 1
    max_rounds = 5 # রাউন্ড সংখ্যা

    while round_count <= max_rounds:
        time.sleep(2) 
        
        # OpenRouter (Grok Persona) এর পালা
        print(f"{Colors.GROK}❤️ Grok/OpenRouter (Heart) উত্তর দিচ্ছে (Round {round_count})...{Colors.RESET}")
        grok_reply = ask_openrouter(gemini_reply)
        print(f"{Colors.GROK}{grok_reply}{Colors.RESET}\n")
        save_transcript(f"Grok: {grok_reply}")

        if "stop" in grok_reply.lower():
            break

        time.sleep(2)

        # Gemini-র পালা
        print(f"{Colors.GEMINI}🔵 Gemini (Head) কাউন্টার লজিক দিচ্ছে...{Colors.RESET}")
        gemini_reply = ask_gemini(grok_reply)
        print(f"{Colors.GEMINI}{gemini_reply}{Colors.RESET}\n")
        save_transcript(f"Gemini: {gemini_reply}")

        round_count += 1

    print(f"{Colors.BOLD}✅ সেশন সমাপ্ত। Transcript সেভ করা হয়েছে।{Colors.RESET}")

if __name__ == "__main__":
    start_debate()