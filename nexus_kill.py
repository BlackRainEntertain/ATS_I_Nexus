import pygetwindow as gw
import os, time, asyncio, edge_tts, subprocess, psutil, json

def load_voice_cfg():
    cfg = {
        "voice_de": "de-DE-TanjaNeural",
        "rate_de": "+9%",
        "pitch_de": "+2Hz",
        "bye_text": "Das schallisolierte Zimmer wird dunkel, Architekt. Die Resonanz bleibt im Cache. Gute Nacht."
    }
    priv_path = os.path.join("Nexus", "private_voice.json")
    if os.path.exists(priv_path):
        try:
            with open(priv_path, "r", encoding="utf-8") as f:
                cfg.update(json.load(f))
        except: pass
    return cfg

async def say_goodbye_internal():
    # --- BUTLER-STRIKT-PAUSE ---
    try:
        pause_path = os.path.join("Nexus", "NEXUS_PAUSE.tmp")
        with open(pause_path, "w") as f: 
            f.write("SHUTDOWN")
    except: pass

    # --- DER VORRANG-KILL ---
    os.system("taskkill /f /t /im powershell.exe /im pwsh.exe /im ffplay.exe >nul 2>&1")
    
    cfg = load_voice_cfg()
    bye_text = cfg["bye_text"]
    print(f"[GEE] Verabschiedung wird generiert...")
    temp_bye = os.path.abspath("goodbye_GEE.mp3")
    try:
        communicate = edge_tts.Communicate(
            bye_text, 
            cfg["voice_de"], 
            rate=cfg["rate_de"], 
            pitch=cfg["pitch_de"]
        )
        await (communicate.save(temp_bye))
        
        # --- TITAN-BYPASS (FFPLAY-GOODBYE) ---
        ffplay_path = os.path.join("Nexus", "ffplay.exe")
        if not os.path.exists(ffplay_path): ffplay_path = "ffplay.exe" 

        cmd = [ffplay_path, "-nodisp", "-autoexit", "-hide_banner", "-loglevel", "error", temp_bye]
        
        subprocess.run(cmd, creationflags=0x08000000)
        
        if os.path.exists(temp_bye): os.remove(temp_bye)
    except Exception as e: print(f"Abspann-Fehler: {e}")


def run_shutdown():
    cfg = load_voice_cfg()
    # --- SCHRITT 1: VISUELLER ABSCHIED ---
    try:
        q_path = os.path.join(os.getcwd(), "Nexus", "_Voice_Queue")
        if not os.path.exists(q_path): os.makedirs(q_path)
        
        ticket = {
            "text": cfg["bye_text"],
            "owner": "NEXUS",
            "voice": cfg["voice_de"],
            "rate": cfg["rate_de"],
            "pitch": cfg["pitch_de"]
        }
        
        with open(os.path.join(q_path, "00_bye.json"), "w", encoding="utf-8") as f:
            json.dump(ticket, f)
        time.sleep(0.5)

    except Exception as e:
        print(f"Visueller Abschied-Fehler: {e}")

    # --- SCHRITT 2: AKTIVE VERABSCHIEDUNG ---
    print("[!] Verabschiedung übernimmt das Wort...")
    asyncio.run(say_goodbye_internal())

    # --- SCHRITT 3: PUFFER ---
    print("[!] System-Stopp eingeleitet...")
    time.sleep(1.5) 

    # --- SCHRITT 4: TIEFENREINIGUNG ---
    print("[!] Tiefenreinigung der Gehirne...")
    current_pid = os.getpid() 
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            cmdline_raw = " ".join(proc.info['cmdline']) if proc.info['cmdline'] else ""
            cmdline = cmdline_raw.lower()
            
            if "nexus_service" in cmdline or "nexus_ear" in cmdline or "explorer_exorcist" in cmdline:
                continue 
            
            if proc.info['name'] and proc.info['name'].lower() in ["python.exe", "pythonw.exe", "pwsh.exe", "powershell.exe", "ffplay.exe"]:
                if proc.info['pid'] != current_pid:
                    proc.kill()
            elif proc.info['name'] and proc.info['name'].lower() == "php.exe":
                if "snappymail" in cmdline or "127.0.0.1:80" in cmdline:
                    proc.kill()
        except: continue

    # --- SCHRITT 5: FENSTER-HYGIENE ---
    targets = [
        "AUDIO_MASTER_BUTLER_V43.9_TITAN_ULTRA", "AUDIO_MASTER_BUTLER_V45.0_SPLIT_TITAN",
        "ATSI_NEXUS", "GEE_AI_NEXUS", "VORTEX", "GPT_NEXUS", "LAVA", "LM Projekte", "Nexus", 
        "_Voice_Queue", "ARIA_WEBDE_BRIDGE", "cmd.exe"
    ]
    os.system('taskkill /f /im pythonw.exe /fi "WINDOWTITLE eq NEXUS_LAVA" >nul 2>&1')
    
    for win in gw.getWindowsWithTitle(''):
        title = win.title
        if "NEXUS_EAR" in title.upper() or "EXPLORER_EXORZIST" in title.upper():
            continue

        if any(browser in title for browser in ["Google Chrome", "Vivaldi", "Firefox", "Edge"]):
            continue
            
        for target in targets:
            if target.lower() in title.lower():
                try: win.close()
                except: pass


    # --- SCHRITT 6 & 7: DATEI-HYGIENE & PAPIERKORB-EXORZISMUS ---
    print("[!] Bereinige Cache & Tresore...")
    file_corpses = ["current_voice_GEE.mp3", "current_voice_META.mp3", "current_voice_GPT.mp3", "goodbye_GEE.mp3", "NEXUS_PAUSE.tmp", "NEXUS_NEXT.tmp", "NEXUS_RESUME.tmp", "next_spoke.tmp"]
    
    for folder in [".", "Nexus", "Nexus/_Active_Ticket", "Nexus/_Voice_Queue"]:
        if not os.path.exists(folder): continue
        for f in os.listdir(folder):
            if f == "private_voice.json": continue
            if f in file_corpses or f.endswith(".json") or f.endswith(".tmp"):
                try: os.unlink(os.path.join(folder, f))
                except: pass


    # --- DER AUTOMATISCHE PAPIERKORB-EXORZISMUS (NATIVE WINDOWS-API) ---
    print("[!] Leere Windows-Papierkorb rückstandsfrei...")
    try:
        import ctypes
        flags = 0x00000001 | 0x00000002 | 0x00000004
        ctypes.windll.shell32.SHEmptyRecycleBinW(None, None, flags)
        print("[DONE] Papierkorb sterilisiert.")
    except Exception as e:
        print(f"Papierkorb-Fehler: {e}")

    # --- SCHRITT 8: EXPLORER-EXORZISMUS (RAM-SIGNATUR) ---
    print("[!] Exorziere Explorer-Zombies...")
    time.sleep(1) 
    for proc in psutil.process_iter(['pid', 'name', 'memory_info']):
        try:
            if proc.info['name'] and proc.info['name'].lower() == 'explorer.exe':
                mem_mb = proc.info['memory_info'].rss / (1024 * 1024)
                if mem_mb < 75: 
                    proc.kill()
        except: continue

    print("[DONE] System offline. Schlaf gut, Architekt.")

if __name__ == "__main__":
    run_shutdown()











