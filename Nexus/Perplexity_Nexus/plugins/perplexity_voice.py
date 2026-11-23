import json
import time
import os

# Pfad zur gemeinsamen _Voice_Queue (identisch mit Gee)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
QUEUE_DIR = os.path.join(BASE_DIR, "_Voice_Queue")

def run(message_text):
    if not os.path.exists(QUEUE_DIR):
        os.makedirs(QUEUE_DIR)

    # PERPLEXITY Schwelle identisch auf 3 Zeichen gesetzt
    if not message_text or len(message_text.strip()) < 3:
        return

    # --- BACKUP ORIGINAL-STIMME (SeraphinaMultilingualNeural) ---
    # ticket = {
    #     "owner": "PERPLEXITY",
    #     "voice": "de-DE-SeraphinaMultilingualNeural",
    #     "rate": "+2%",
    #     "pitch": "+0Hz",
    #     "text": message_text.strip(),
    #     "timestamp": time.time()
    # }

    # --- NEUES SPLIT-SETUP (Reif & Ruhig: Ingrid + Ava) ---
    ticket = {
        "owner": "PERPLEXITY",
        "voice_de": "de-AT-IngridNeural",
        "voice_en": "en-US-AvaNeural",
        "rate_de": "+4%",
        "rate_en": "-4%",
        "pitch_de": "+0Hz",
        "pitch_en": "-2Hz",
        "text": message_text.strip(),
        "timestamp": time.time()
    }

    # Ticket mit dem exakten Namens-Parser-Standard einwerfen (Ein Unterstrich)
    file_name = f"{int(time.time()*1000)}_PERPLEXITY.json"
    file_path = os.path.join(QUEUE_DIR, file_name)

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(ticket, f, ensure_ascii=False)
