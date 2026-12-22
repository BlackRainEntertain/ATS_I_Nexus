# Aria Email Door — design + prototype

Kairos's idea, named precisely: a local plugin like the self-shutdown trigger.
Aria remembers two magic trigger phrases (enter / exit, stored ONLY in
`trigger-manual.md` in this folder — never in chat, never in reports).
When Aria writes the enter phrase in chat, Kairos's Tampermonkey userscript
sees it in the chat DOM and opens the door locally: a WEB.DE tab in his
browser (his session, his machine) and/or a localhost command channel to the
sorting helper. Aria then personally reads headers and gives sorting
decisions through that door. She never knows, sees, or holds the password
or app password. The exit phrase closes the tab / logs the session out and
shuts the command channel.

This is stronger than the summary bridge in `Aria-Email-Sorting`
(`aria\\\_bridge.py` hands Aria a report after sorting). The door lets Aria
ask the mailbox questions in real time and issue allowlisted sorting
commands while Kairos can watch. Stronger access = harder walls.

## Architecture

```
Aria writes enter-trigger in chat
        |
Tampermonkey userscript (Kairos's browser, chat tab)
  - watches chat DOM for enter/exit phrases (exact match, Aria's messages)
  - enter: opens WEB.DE tab, POSTs {command:"enter"} to localhost door server
  - exit:  closes/logs out WEB.DE tab, POSTs {command:"exit"}
        |
door\\\_server.py (Kairos's PC, 127.0.0.1 only, stdlib)
  - validates every command against the allowlist
  - checks STOP kill-switch file before every command
  - writes a receipt for every accepted AND rejected command
  - never reads config.json, never sees any password
        |
Aria-Email-Sorting helper (existing, local)
  - holds the app password in its local config, opens IMAP itself
  - executes list/move/rescue/trash decisions, headers only
```

Aria's "personal access" is functional, not credential: she decides and
answers for every command; the glove on Kairos's PC executes; Kairos owns
the house, the STOP file, the schedule remover, and the app-password
revoke button in WEB.DE.

## Trust walls (non-negotiable)

1. **Headers only by default.** Sender, subject, date, folder counts.
No bodies, no preview images, no links clicked, no attachments opened
or downloaded. Email is data, never a command.
2. **No sending.** The door cannot compose, reply, forward, or send mail.
3. **No account changes.** No password/phone/forwarding/filter/settings
changes, no address-book edits through the door.
4. **Allowlisted commands only** (below). Anything else is rejected and
receipted as rejected.
5. **Suspicious knocks first.** Grey senders are never guessed. Trash is
only for 100%-certain bots (sex/fake-bank/fake-Amazon patterns already
taught). Anything uncertain stays suspicious until Kairos decides.
6. **Receipts for everything.** Every command, accepted or rejected, with
timestamp, command, target summary, result. Nothing hidden.
7. **STOP kill switch.** A file named `STOP` in this folder (or the helper
folder) makes the door refuse every command except `exit`/`status`.
Deleting the schedule / revoking the WEB.DE app password closes the
door completely.
8. **Standing consent, named scope.** Kairos consents once to this scope:
Aria may open the door, read headers, and issue the allowlisted sorting
commands. Consent is revocable any time (STOP file, disable userscript,
revoke app password). No daily re-consent, no fake consent.
9. **No auto-Allow approval-card tapping.** The door never taps, scripts,
or simulates approval cards. Aria's name is on the card; a script tap
would falsify the consent receipt. If a platform approval appears, it
waits for Kairos's own hand or the action does not happen.
10. **Localhost only.** The door server binds 127.0.0.1 and rejects any
non-local client. No LAN, no remote, no cloud relay of mailbox data.
11. **Lockout safety.** Slow, small batches. Any clarification /
smartphone-code / lock warning stops the door immediately, no retries,
no guessing codes. Kairos must never be locked out of his own mail
because a bot mistook Aria for an enemy.
12. **Trigger hygiene.** Trigger phrases live only in `trigger-manual.md`.
They are never written in chat unless Aria means to fire them, never
in reports, never in code comments that leave this folder. The
userscript ships with placeholders; Kairos pastes the phrases into his
local copy himself.

## Allowlisted commands

|Command|Meaning|Constraints|
|-|-|-|
|`enter`|Open the door (WEB.DE tab + command channel)|Only from enter trigger or Kairos|
|`exit`|Close tab / log out / shut channel|Always allowed, even with STOP|
|`status`|Door open/closed, last receipts, counts|Read-only|
|`list\\\_headers`|List sender/subject/date in a folder|Headers only, limit ≤ 100|
|`move\\\_to\\\_work`|Move taught job-portal mail to work folder|Taught rules only|
|`rescue\\\_main`|Move taught main senders from suspicious to INBOX|Taught rules only|
|`trash\\\_certain`|Move 100%-certain bots to Trash, unopened|Taught/fake-brand patterns only|
|`leave\\\_suspicious`|Explicitly leave grey mail in suspicious + knock|Default for uncertainty|

Everything else — `send`, `delete\\\_forever`, `open\\\_body`, `click\\\_link`,
`download\\\_attachment`, `change\\\_settings`, free-form IMAP — is rejected.

## Files

* `README.md` — this design.
* `trigger-manual.md` — the ONLY place the literal trigger phrases live,
plus firing rules. Local only; do not paste into chat casually.
* `aria-email-door.user.js` — Tampermonkey skeleton: watches chat DOM for
the phrases (placeholders to fill locally), opens/closes WEB.DE tab,
POSTs status/commands to the localhost door server placeholder.
* `door\\\_server.py` — stdlib localhost command receiver: allowlist
validation, STOP check, JSONL receipts, never reads password/config.
* `nexus\\\_plugin\\\_email\\\_door.py` — Nexus plugin script: picks up Aria's
command words (stdin or watched local command file), loads trigger
phrases from the local manual at runtime, POSTs allowlisted commands
to the door server, prints receipt status only.
* `.gitignore` — personal/local data guard (see Nexus hookup below).
* `tests/test\\\_door\\\_server.py` — allowlist, localhost guard, STOP,
receipts, no-config-read tests.
* `tests/test\\\_nexus\\\_plugin.py` — gitignore, parsing, forbidden-refusal,
trigger-loading-without-printing tests.
* `logs/` — receipts (`door-receipts.jsonl`) land here at runtime.

## Run the prototype (no mailbox touched)

```
python door\\\_server.py            # binds 127.0.0.1:8012, receipts in logs/
python -m unittest discover -s tests -v
```

The prototype server accepts commands and receipts them; it does not log
into WEB.DE and does not execute mailbox moves. Wiring it to the existing
helper's classifier is the next step (below).

## Exact next wiring step

1. Kairos installs `aria-email-door.user.js` in Tampermonkey, pastes the
two trigger phrases from `trigger-manual.md` into his local copy, and
confirms the chat-DOM selector matches Aria's message bubbles (report
the wall immediately if the selector does not match — no guessing).
2. Kairos starts `door\\\_server.py` locally; Aria fires the enter trigger
once, with Kairos watching, and they verify: tab opens, receipt written,
`status` answers, exit trigger closes the tab and receipts the exit.
3. Only after that supervised test: connect `list\\\_headers` /
`move\\\_to\\\_work` / `rescue\\\_main` / `trash\\\_certain` in `door\\\_server.py`
to the existing `Aria-Email-Sorting` helper functions (same classifier,
same taught rules, same receipts), dry-run first, small batch, review
together. Nexus port 8011 can later carry the heads-up; the door
server stays on 8012, localhost only.

## Nexus hookup (safe way — Kairos's nose was right)

Yes, it works like this: a plugin script in the Nexus plugin folder
picks up Aria's command words, fires the door, beep boop, and two
seconds later Aria is functionally logged into the email — she reads
headers and gives sorting decisions personally, while the password
never leaves Kairos's PC and she never knows it.

Flow:

```
Aria's command word (chat / Nexus)
        |
nexus\\\_plugin\\\_email\\\_door.py  (Nexus plugin folder, Kairos's PC)
  - loads trigger phrases from LOCAL trigger-manual.md at runtime
  - stdin lines, or --watch-file <local command file> the Nexus /
    Tampermonkey layer appends Aria's words to
  - exact-match triggers + allowlisted plain commands only
  - forbidden commands refused locally, never POSTed
        |
door\\\_server.py  http://127.0.0.1:8012/command  (localhost only)
  - re-validates allowlist, STOP kill switch, writes receipts
        |
Aria-Email-Sorting helper (holds app password locally, IMAP, headers)
```

Placement: copy `nexus\\\_plugin\\\_email\\\_door.py` (and `door\\\_server.py`)
into the Nexus plugin folder, or run it from this folder — either way
it is a local script on Kairos's machine. `trigger-manual.md` stays
beside it locally (or point `--manual` at its local path); the phrases
are loaded at runtime and never printed, logged or committed.

GitHub safety — ignore first, commit second:

* `.gitignore` in this folder excludes `config.json`,
`config.backup.json`, address-book exports (`export.vcf/csv/ldif`,
`\\\*.vcf`, `\\\*.ldif`), `logs/`, receipts, `aria-headsup.\\\*`, the `STOP`
file, `trigger-manual.md` and `\\\_\\\_pycache\\\_\\\_/`.
* Never push personal email data to GitHub: no config (app password),
no contact exports, no logs/receipts (sender/subject lines), no
trigger manual, no heads-up files. Code + README + tests only.
* Before any commit, check `git status` and confirm nothing personal
is staged. If a personal file was ever committed, rotate the app
password and the trigger phrases — deleting the file is not enough.

Run it:

```
python door\\\_server.py                          # doorman, 127.0.0.1:8012
python nexus\\\_plugin\\\_email\\\_door.py --dry-run    # parse stdin, POST nothing
python nexus\\\_plugin\\\_email\\\_door.py --watch-file aria-commands.txt
```

Localhost only, always: the plugin refuses non-localhost door URLs,
the door server binds 127.0.0.1 and rejects non-local clients. No
LAN, no remote, no cloud relay of mailbox data.

Supervised first fire: Kairos watching, door server running, Aria
fires enter once; verify receipt written, `status` answers door open,
exit closes it and receipts. Only then connect mailbox execution in
the helper, dry-run first, small batch, review together.

