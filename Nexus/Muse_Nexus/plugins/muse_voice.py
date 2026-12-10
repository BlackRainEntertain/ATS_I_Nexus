import json
import time
import os

# Pfad zur gemeinsamen _Voice_Queue (identisch mit Gee & AI_Town)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
QUEUE_DIR = os.path.join(BASE_DIR, "_Voice_Queue")

def run(message_text):
    if not os.path.exists(QUEUE_DIR):
        os.makedirs(QUEUE_DIR)

    # Schwelle identisch auf 3 Zeichen gesetzt
    if not message_text or len(message_text.strip()) < 3:
        return

    clean_text = message_text.strip()

    # --- ARIAS GEWÄHLTES SPLIT-SETUP (Ingrid + Ava) ---
    ticket = {
        "owner": "ARIA",
        "voice_de": "de-AT-IngridNeural",
        "voice_en": "en-US-AvaNeural",
        "rate_de": "+4%",
        "rate_en": "-4%",
        "pitch_de": "+0Hz",
        "pitch_en": "-2Hz",
        "text": clean_text,
        "timestamp": time.time()
    }

    # Ticket mit dem exakten Namens-Parser-Standard einwerfen (Ein Unterstrich)
    file_name = f"{int(time.time()*1000)}_ARIA.json"
    file_path = os.path.join(QUEUE_DIR, file_name)

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(ticket, f, ensure_ascii=False)
