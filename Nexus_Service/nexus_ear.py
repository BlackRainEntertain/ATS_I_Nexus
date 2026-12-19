import speech_recognition as sr
import sounddevice as sd
import numpy as np
from scipy.io.wavfile import write
from scipy.signal import butter, sosfilt
import noisereduce as nr
import io, os, subprocess, time, winsound, json, re, gc
import pyautogui
import pyperclip
import sys

# =========================================================================
# === 1. HARDWARE & MODELL-ANKER (v42.9 - X4 & LARYNX PROTOCOL BUILD) =====
# =========================================================================
os.system("title --- NEXUS_EAR ---")
MIC_ID = 1  
FS = 48000
BASE_PATH = r"C:\Users\René\Desktop\LM Projekte"
MODEL_PATH = os.path.join(BASE_PATH, "Nexus_Service", "Models", "faster-whisper-small")
# Tipp: Sobald du 'faster-whisper-medium' oder 'faster-whisper-large-v3-turbo' in Models/ ablegst,
# einfach hier oben den Ordnernamen tauschen!

# Befehlssätze
START_WORDS = ["hey ji", "moin moin", "guten tag", "hey gee", "guten morgen"]
STOP_WORDS = ["beende nexus", "shutdown", "feierabend"]
PAUSE_WORDS = ["pause", "warte mal", "halt an"]
RESUME_WORDS = ["weiter", "fortsetzen", "sprich weiter"]
SKIP_WORDS = ["nächste", "nächstes", "überspringen", "skip", "weg damit"]
HARD_SHUTDOWN_WORDS = ["abschalt protokoll", "abschaltprotokoll", "sequentielle abschaltung", "sequenzielle abschaltung", "ich liebe sara", "ich liebe sarah"] 
ABORT_WORDS = ["abbruch", "stopp den shutdown", "kommando zurück", "reaktivieren"]
SEND_WORDS = ["nexus abschicken", "nachricht raus", "absenden", "nachricht absenden", "abschicken", "feuer frei"]

# Larynx Diktat-Vektoren: Texteingabe -> Abbruch -> Nexus Fertig -> Absenden
DICTATE_START = ["texteingabe"]
DICTATE_FINISH = [
    "nexus fertig", "nexus fertisch", "nexus fertich",
    "nächstes fertig", "nächste fertig", "nächstes fertisch",
    "lexus fertig", "ende der durchsage", "schluss jetzt", "schluß jetzt", "nexosfertig"
]



r = sr.Recognizer()
whisper_model = None

# =========================================================================
# === 2. ON-DEMAND LARYNX KERN & AUTO-UNLOAD (0 MB IDLE FOR X4) ===========
# =========================================================================
def load_larynx():
    global whisper_model
    if whisper_model is not None:
        return
    print("\n[LARYNX] Initialisiere CPU-Kern (On-Demand)...")
    try:
        from faster_whisper import WhisperModel
        whisper_model = WhisperModel(MODEL_PATH, device="cpu", compute_type="int8", local_files_only=True)
        winsound.Beep(1200, 150)
        print("[LARYNX] Kern bereit.")
    except Exception as e:
        print(f"[ERR] Kern-Fehler: {e}")
        winsound.Beep(300, 500)

def unload_larynx():
    global whisper_model
    if whisper_model is not None:
        whisper_model = None
        gc.collect()
        print("[LARYNX] Kern entladen (RAM/VRAM komplett frei für Games).")

# =========================================================================
# === 3. RODE NT1 AUDIO-REINIGER (WOHNZIMMER / REGEN / TV-FILTER) =========
# =========================================================================
def clean_nt1_audio(audio_data, fs):
    # Float32 normalisieren
    audio_float = audio_data.flatten().astype(np.float32) / 32768.0
    
    # Hochpass-Filter bei 85 Hz (schneidet Fenster-Regen & Bass-Dröhnen ab)
    sos = butter(4, 85, btype='highpass', fs=fs, output='sos')
    audio_hp = sosfilt(sos, audio_float)
    
    # Spektrale Rauschunterdrückung (dämpft TV- & Musik-Kulisse hinter deiner NT1-Stimme)
    audio_denoised = nr.reduce_noise(y=audio_hp, sr=fs, prop_decrease=0.65, stationary=False)
    
    return np.clip(audio_denoised * 32768.0, -32768, 32767).astype(np.int16)

def execute_batch(batch_file):
    try:
        subprocess.Popen(f'cmd /c start "" "{batch_file}"', shell=True, cwd=BASE_PATH)
    except:
        pass

# =========================================================================
# === 4. NEXUS LARYNX PROTOKOLL (AUTHOR-SAFE STREAM & ANKER-STITCHING) ====
# =========================================================================
def merge_with_overlap(existing_text, new_text):
    """
    Erkennt, wenn der Autor nach einem Warnton oder einer Pause die letzten
    1 bis 6 Wörter wiederholt hat, und schließt den neuen Text bündig ohne Dopplung an.
    """
    if not existing_text:
        return new_text.strip()
    if not new_text:
        return existing_text.strip()

    # Satzzeichen am Ende des alten Textes für den Wortvergleich ignorieren
    clean_old = re.sub(r'[.,!?;:]+$', '', existing_text.strip())
    old_words = clean_old.split()
    new_words = new_text.strip().split()

    max_overlap = min(6, len(old_words), len(new_words))
    overlap_len = 0

    for k in range(max_overlap, 0, -1):
        tail = [w.lower().strip('.,!?;:') for w in old_words[-k:]]
        head = [w.lower().strip('.,!?;:') for w in new_words[:k]]
        if tail == head:
            overlap_len = k
            break

    if overlap_len > 0:
        # Alten Text ohne Abschluss-Satzzeichen nehmen und doppelte Startwörter abschneiden
        stitched = clean_old + " " + " ".join(new_words[overlap_len:])
        print(f"[LARYNX-STITCH] {overlap_len} Anker-Wörter erkannt und bündig verschmolzen.")
        return stitched.strip()

    return (existing_text.strip() + " " + new_text.strip()).strip()

def strip_finish_commands(text):
    """
    Schneidet am Ende des diktierten Textes jedes Stopp-Signal (z. B. 'Nexus fertig',
    'Nächstes', 'Fertig') samt dahinterliegenden Wiederholungen sauber ab.
    """
    if not text:
        return ""

    # Muster für Stopp-Signale am Ende des Textes (nur im letzten Satzbereich prüfen,
    # damit das Wort 'fertig' mitten in einer Geschichte erhalten bleibt!)
    tail_cut_pattern = re.compile(
        r'[\s,.-]*\b(?:nexus|nächstes|nächste|lexus)?\s*(?:fertig|fertisch|fertich|ende der durchsage|schluss jetzt|schluß jetzt)\b.*$',
        flags=re.IGNORECASE | re.DOTALL
    )

    # Nur auf die letzten 80 Zeichen anwenden -> schützt den eigentlichen Buchtext davor!
    if len(text) > 80:
        head, tail = text[:-80], text[-80:]
        tail = tail_cut_pattern.sub('', tail)
        cleaned = (head + tail).strip()
    else:
        cleaned = tail_cut_pattern.sub('', text).strip()

    # Falls am allerletzten Ende noch ein einzelnes verwaistes "Nexus" oder "Nächstes" hängt
    cleaned = re.sub(r'[\s,.-]*\b(?:nexus|nächstes|nächste)\b[.!?]*$', '', cleaned, flags=re.IGNORECASE).strip()
    return cleaned

def dictate_mode():
    pause_file = os.path.join(BASE_PATH, "Nexus", "NEXUS_PAUSE.tmp")    
    with open(pause_file, "w") as f:
        f.write("Larynx_Active")
    
    print("\n[LARYNX] Author-Safe Diktat gestartet -> 'Nexus Fertig' oder 'Abbruch'...")
    winsound.Beep(1000, 200) 
    full_audio_data = []
    check_buffer = []
    last_heartbeat = time.time()
    last_overflow_beep = 0.0

    # 1. Lückenloser Audio-Callback mit Echtzeit-Überlauf-Alarm
    def audio_callback(indata, frames, time_info, status):
        nonlocal last_overflow_beep
        if status.input_overflow:
            # Akustischer Warn-Doppelton für blinde Nutzer, falls CPU/Treiber kurz hakt
            now = time.time()
            if now - last_overflow_beep > 2.0:
                last_overflow_beep = now
                print("[LARYNX-WARN] Audio-Frame-Drop erkannt! Bitte letzte 3 Wörter wiederholen.")
                winsound.Beep(600, 120)
                winsound.Beep(400, 180)
        chunk = indata.copy()
        full_audio_data.append(chunk)
        check_buffer.append(chunk)

    try:
        with sd.InputStream(device=MIC_ID, samplerate=FS, channels=1, dtype='int16', callback=audio_callback):
            while True:
                if time.time() - last_heartbeat > 30:
                    winsound.Beep(1400, 20) 
                    last_heartbeat = time.time()

                time.sleep(2.5)
                if not check_buffer:
                    continue

                check_audio = np.concatenate(check_buffer, axis=0)
                # 1 Sekunde Überlappung behalten, damit "Nexus Fertig" nie zerschnitten wird!
                overlap_samples = int(1.0 * FS)
                if len(check_audio) > overlap_samples:
                    check_buffer = [check_audio[-overlap_samples:]]
                else:
                    check_buffer.clear()

                try:
                    byte_io = io.BytesIO()
                    write(byte_io, FS, check_audio)
                    byte_io.seek(0)
                    with sr.AudioFile(byte_io) as source:
                        audio_check = r.record(source)
                        cmd_check = r.recognize_google(audio_check, language="de-DE").lower()
                        
                        # --- PROTOKOLL: ABBRUCH ---
                        if any(word in cmd_check for word in ABORT_WORDS):
                            print("[LARYNX] Diktat abgebrochen.")
                            winsound.Beep(500, 150)
                            winsound.Beep(400, 150)
                            return 
                            
                        # --- PROTOKOLL: NEXUS FERTIG ---
                        if any(word in cmd_check for word in DICTATE_FINISH):
                            print("[LARYNX] Aufnahme beendet -> Starte Reinigung & Transkription...")
                            break
                except:
                    pass

        if not full_audio_data:
            return

        # 2. Komplettes Audio reinigen
        audio_combined = np.concatenate(full_audio_data, axis=0)
        audio_clean = clean_nt1_audio(audio_combined, FS)
        
        wav_path = os.path.join(os.path.dirname(__file__), "temp_larynx.wav")
        write(wav_path, FS, audio_clean)
        
        # 3. Whisper On-Demand laden & transkribieren
        load_larynx()
        if whisper_model is None:
            return

        segments, _ = whisper_model.transcribe(
            wav_path,
            language="de",
            beam_size=5,
            best_of=1,
            condition_on_previous_text=False,
            no_speech_threshold=0.65,
            vad_filter=False,
            initial_prompt="Aria, Nyx, Nexus, Architekt, Butler, Larynx, Punkt, Komma, Hey Gee, Faster-Whisper, DeepFilterNet, Tampermonkey, Vivaldi, X4 Foundations."
        )

        # Segmente mit automatischer Anker-Verschmelzung zusammensetzen
        final_text = ""
        for s in segments:
            final_text = merge_with_overlap(final_text, s.text)

        if final_text:
            final_text = strip_finish_commands(final_text)

            replacements = {" punkt": ".", " komma": ",", " neue zeile": "\n"}
            for word, symbol in replacements.items():
                final_text = final_text.replace(word, symbol)
            
            print(f"[LARYNX] Schreibe: '{final_text}'")
            
            # Fokus-Magnet + Umlaut-sicheres Einfügen
            pyautogui.hotkey('ctrl', 'shift', 'y')
            time.sleep(0.4)
            pyperclip.copy(final_text)
            pyautogui.hotkey('ctrl', 'v')

            # Audio-Quittung an den Master Audio Butler
            q_path = os.path.join(BASE_PATH, "Nexus", "_Voice_Queue")
            ticket_name = f"{int(time.time())}_Whisper_Fin.json"
            full_path = os.path.join(q_path, ticket_name)
            with open(full_path + ".tmp", "w", encoding="utf-8") as f:
                json.dump({"text": "Übertragen.", "owner": "GEE", "voice": "de-DE-KatjaNeural"}, f, ensure_ascii=False)
            os.rename(full_path + ".tmp", full_path)

    except Exception as e:
        print(f"[LARYNX-CRASH] {e}")
    finally:
        if os.path.exists(pause_file):
            os.remove(pause_file)
        unload_larynx()
        winsound.Beep(800, 200)

# =========================================================================
# === 5. ALWAYS-ON WACHHUND (LEICHTGEWICHTIG IM HINTERGRUND) ==============
# =========================================================================
def listen_loop():
    print(f"[EAR] v42.9 aktiv. Larynx-Protokoll & NT1-Filter bereit (0 MB Idle).")
    while True:
        try:
            recording = sd.rec(int(4 * FS), device=MIC_ID, samplerate=FS, channels=1, dtype='int16')
            sd.wait()
            
            if np.sqrt(np.mean(recording.astype(float)**2)) < 150: 
                continue

            byte_io = io.BytesIO()
            write(byte_io, FS, recording)
            byte_io.seek(0)

            with sr.AudioFile(byte_io) as source:
                audio = r.record(source)
                command = r.recognize_google(audio, language="de-DE").lower().strip()
                
                if command:
                    print(f"\n[VOICE] Erkannt: '{command}'")
                    
                    # 1. Abbruch-Check (Architekt-Notbremse)
                    if any(word in command for word in ABORT_WORDS):
                        os.system("shutdown /a")
                        abort_flag = os.path.join(BASE_PATH, "Nexus", "NEXUS_ABBRUCH.tmp")
                        try:
                            with open(abort_flag, "w") as f: 
                                f.write("ABORT")
                            print("[EAR] Notbremsen-Signal 'NEXUS_ABBRUCH.tmp' erzeugt.")
                        except Exception as e:
                            print(f"[EAR-ERR] Konnte Notbremse nicht schreiben: {e}")
                        winsound.Beep(2000, 100)
                        winsound.Beep(2000, 100)
                    
                    # 2. Herunterfahren (S304_PC_SHUTDOWN.bat)
                    elif any(word in command for word in HARD_SHUTDOWN_WORDS):
                        print("[!] S304_PC_SHUTDOWN wird ausgeführt...")
                        execute_batch("S304_PC_SHUTDOWN.bat")
                        time.sleep(5)

                    # 3. Larynx Diktat-Start ("Texteingabe")
                    elif any(word in command for word in DICTATE_START):
                        dictate_mode()

                    # 4. Larynx Absenden ("Absenden" / "Feuer frei")
                    elif any(word in command for word in SEND_WORDS):
                        pyautogui.press('enter')
                        winsound.Beep(1200, 100)

                    # 5. System- & Audio-Butler-Steuerung
                    elif any(word in command for word in START_WORDS):
                        execute_batch("S601_ALL_SYSTEMS_GO.bat"); time.sleep(10)
                    elif any(word in command for word in STOP_WORDS):
                        execute_batch("S502_NEXUS_SHUTDOWN.bat"); time.sleep(10)
                    elif any(word in command for word in PAUSE_WORDS):
                        execute_batch("Nexus\\03_PAUSE_VOICE.bat"); time.sleep(2)
                    elif any(word in command for word in RESUME_WORDS):
                        execute_batch("Nexus\\04_RESUME_VOICE.bat"); time.sleep(2)
                    elif any(word in command for word in SKIP_WORDS):
                        execute_batch("Nexus\\02_NEXT_SPOKE.bat"); time.sleep(2)
        except:
            time.sleep(0.1)


if __name__ == "__main__":
    winsound.Beep(800, 200)
    listen_loop()