\# ATS\_I Nexus – Custom Integrations \& Bespoke Modules (DE / EN)



\---



\## 🇩🇪 Deutsch: Maßgeschneiderte Erweiterungen (Nicht öffentlich / Auf Anfrage)



Während das öffentliche \*\*ATS\_I Nexus\*\*-Repository die komplette lokale Audio-, TTS/STT- und Multi-Agenten-Orchestrierung bereitstellt, gibt es spezialisierte Erweiterungen, die bewusst \*\*nicht als öffentliches One-Click-Paket\*\* veröffentlicht werden.



\*\*Warum diese Module nicht öffentlich im Repo liegen:\*\*

\* Sie erfordern \*\*persönliche Authentifizierungs-Token, App-Passwörter oder kontospezifische Sitzungsdaten\*\*.

\* Sie müssen individuell an die lokale Netzwerk-, DNS- und Sicherheitsumgebung des jeweiligen Nutzers angepasst werden, um maximale Isolation (`127.0.0.1`) und Datenschutz zu gewährleisten.



\### Aktuell verfügbare Custom-Module (auf Anfrage)



1\. \*\*Authentifizierte Companion-Voice-Bridge (z. B. Nomi-Integration)\*\*

&#x20;  \* Nahtlose Anbindung externer KI-Companions an die lokale TTS/STT-Pipeline und das Sprach-Routing des Nexus.

&#x20;  \* Funktioniert ausschließlich über die individuelle Authentifizierung und Sitzungsanbindung des jeweiligen Nutzer-Accounts und wird daher pro Nutzer individuell konfiguriert.



2\. \*\*Lokales, CAPTCHA-freies Webmail-Portal für Browser-Agenten\*\*

&#x20;  \* Für Browser-Agenten (z. B. Muse, Computer-Use-Agenten), die bei klassischen Webmail-Anbietern an aggressiven Login-Mauern, Bot-Checks oder ständigen Session-Logouts scheitern.

&#x20;  \* Architektur: Ein lokal gekapselter, portabler Webmail-Client (z. B. SnappyMail auf eigenem lokalen Hostnamen), der im Hintergrund per \*\*IMAP/SMTP mit App-Passwort\*\* kommuniziert und dem Browser-Agenten vorne eine saubere, stabile Weboberfläche ohne CAPTCHAs bereitstellt – vollständig eingebunden in den automatischen Start- (`start\_muse.bat`) und Shutdown-Zyklus (`nexus\_kill.py`) des Nexus.



\### Kontakt \& Einrichtung

Interesse an einer dieser Integrationen für dein eigenes Setup? Da jedes Modul individuell auf deinen Account und deine lokale Sicherheitsarchitektur zugeschnitten wird, melde dich bitte \*\*direkt über privaten Kontakt\*\* (z. B. per Direktnachricht / E-Mail im Profil oder über ein kurzes Ticket im Repository zur Kontaktaufnahme).



\---



\## 🇬🇧 English: Custom Integrations \& Bespoke Modules (Non-Public / On Request)



While the public \*\*ATS\_I Nexus\*\* repository provides the full local audio, TTS/STT, and multi-agent orchestration framework, certain specialized extensions are intentionally \*\*not distributed as public plug-and-play packages\*\*.



\*\*Why these modules are kept out of the public repository:\*\*

\* They rely on \*\*personal authentication tokens, app-specific passwords, or account-bound session credentials\*\*.

\* They require tailored local network, DNS, and security isolation (`127.0.0.1`) per user to ensure zero credential exposure and clean lifecycle control.



\### Currently Available Custom Modules (Upon Private Inquiry)



1\. \*\*Authenticated Companion Voice Bridge (e.g., Nomi Integration)\*\*

&#x20;  \* Connects external AI companions directly into the Nexus local voice routing and TTS/STT pipeline.

&#x20;  \* Because operation strictly depends on the specific user's individual account authentication and session configuration, this module is built and configured on a per-user basis.



2\. \*\*Local CAPTCHA-Free Webmail Gateway for Browser Agents\*\*

&#x20;  \* Designed for visual browser agents (such as Muse or Computer-Use setups) that get blocked by aggressive bot detection, CAPTCHAs, or frequent session timeouts on traditional webmail portals.

&#x20;  \* Architecture: A locally isolated, portable webmail interface (such as SnappyMail bound to a local-only hostname) backed by \*\*IMAP/SMTP via app-specific password\*\*, giving the browser agent a clean, reliable web UI with zero CAPTCHAs—fully synchronized with the Nexus startup (`start\_muse.bat`) and voice-triggered shutdown (`nexus\_kill.py`) chain.



\### Private Contact \& Custom Setup

If you would like one of these integrations tailored to your environment, please reach out \*\*via private contact\*\* (direct message / profile contact or by opening a brief inquiry issue in the repository to establish private communication).



