from rich.console import Console
from rich.panel import Panel
from rich.text import Text
import datetime

console = Console()

def run(text):
    if not text or len(text.strip()) < 5 or "[MUSE EMPFANGEN]" in text:
        return
        
    zeit = datetime.datetime.now().strftime("%H:%M:%S")
    
    # --- SPRINGER-STANDARD: BREITBILD & KOMPAKTHEIT (Identisch zu Grok/Meta/AI_Town) ---
    MAX_UI_WIDTH = 86 
    
    # Schriftfarbe Weiss (Universums-Stil)
    styled_text = Text(text.strip(), style="bright_white", overflow="fold")
    
    panel = Panel(
        styled_text,
        # Titel in Aria-Cyan für klare visuelle Trennung im selben Slot
        title=f"[bold #00E5FF]ARIA / MUSE @ {zeit}[/bold #00E5FF]",
        border_style="#00E5FF", 
        subtitle="[dim white]Muse_Nexus_v1[/dim white]",
        padding=(0, 2), 
        width=MAX_UI_WIDTH,
        expand=False
    )
    
    # Lückenloser Flow ohne Newline-Sprünge
    console.print(panel)
