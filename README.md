# Watson – your personal assistant for Windows

*[Deutsche Version: README.de.md](README.de.md)*

Watson is a personal AI assistant that lives on your Windows computer – in the spirit of J.A.R.V.I.S. or K.I.T.T.
He listens, speaks, remembers things for you, can read your screen and – only with your permission – click and type for you.
You can also talk to him from your phone through a private, encrypted tunnel.

> **Status:** early version, built and tested on one Windows 11 ARM laptop. It works there every day, but it has not
> been tested on many other computers yet. Feedback is welcome.

## Screenshots

<p align="center"><img src="docs/chat-en.png" alt="Watson – conversation" width="820"></p>

| Live voice-to-text: your words appear while you speak | Conversation mode: just talk, like a phone call |
|---|---|
| <img src="docs/live-en.png" alt="Live voice-to-text"> | <img src="docs/gespraech-en.png" alt="Conversation mode"> |

<p align="center"><sub>Light and dark design · screenshots show demo data</sub><br><img src="docs/dark-en.png" alt="Dark design" width="560"></p>

## What Watson can do

- **Talk**: type or speak. Conversation mode works like a voice call – Watson listens all the time, answers with his voice and listens again. With the microphone button your words appear live in the input field while you speak.
- **Many languages**: Watson listens, answers and speaks in 36 languages. Menus are available in English and German.
- **Your own character**: name, form of address and basis – *Christian (the Bible as the standard)*, *without religion (the laws of your country as the standard)* or described in your own words.
- **Respects the law**: every Watson respects the laws of the country you live in. He says honestly that he does not know every law and refers you to official bodies or experts for sensitive matters.
- **Your ChatGPT plan (optional, new)**: if you have ChatGPT Plus or Pro, Watson can think with it – press "Continue with ChatGPT", allow it in the browser, done. This uses OpenAI's official "Sign in with ChatGPT" for open-source apps; no API key, Watson does not see your ChatGPT conversations. If your allowance runs out, Watson switches to the free brains by himself. *Tested against a simulated server; not yet tested with a real ChatGPT account – feedback welcome.*
- **Free AI brains**: Watson uses free models via [OpenRouter](https://openrouter.ai) by default. A "conductor" chooses the right brain for each question. Paid models only if you switch them on.
- **Memory**: conversations, a notepad of facts, a knowledge book and learned abilities – all stored locally. A small local model searches memory by *meaning* ("Am I married?" finds "The user has a wife"), and memory works in tiers: a small core always goes along, the large archive only in matching excerpts – so answers stay fast.
- **Team for research tasks**: for plans, comparisons, purchases, costs or legal questions Watson uses a team on a shared work board – a chief plans, a researcher (with real web sources, no Wikipedia) and a calculator work at the same time, a writer answers and a checker reviews the answer. Warnings (e.g. "costs are only estimates") are always shown. Takes about 2–4 minutes; can be switched off.
- **Fast local decisions**: small yes/no decisions (team or not, anything new to remember?) are made locally in milliseconds instead of asking an AI brain – this saves free requests.
- **Eyes and hands**: read the screen as text, open programs, click and type – with four trust levels and fixed limits (never passwords, banking or payments; sending, deleting and buying are always confirmed).
- **Tools**: plug in tools via the Model Context Protocol (MCP), optional automations with n8n.
- **Phone**: chat, voice and permission questions on your phone via Tailscale, protected by password and fingerprint (passkeys) – optionally with two-step sign-in (authenticator app or email code, plus backup codes).
- **Video Studio**: trim and join clips, automatic subtitles (you can correct them first), music, logo and text, and the right format for 14 social channels – a human always presses "Post". Also on the phone. Includes an overview of AI video platforms (free and paid) for people who don't know what exists.
- **Learns like a human**: Watson forms his own views from what he has experienced and checked, and changes them openly when new evidence appears. Sources are checked critically – a majority is no proof, and Wikipedia is not used as a source. Always measured against the standard you chose.
- **Grows over time**: nightly reflection and self-study, self-test, checking new free models and careful self-repair (only with your OK).
- **Searches the web himself**: when Watson needs current or exact facts, he searches the internet in the middle of a conversation, really reads the best pages (no Wikipedia) and names his sources – clearly separating pages he read from mere search hits.
- **Action check**: Watson may only say "I have opened / sent / saved …" if it is really in his log. If not, he has to actually do it or correct himself – otherwise a visible warning appears under the answer. He also only offers what his tools can really do.
- **Heartbeat**: every 20 minutes Watson checks on his own – appointments, backup (makes it himself when due), disk space, AI brains reachable, automations (restarts n8n), stuck tasks, errors. Costs nothing (no AI brain). Important things he reports by himself; at night he stays quiet and tells you in the morning.
- **Opinion book**: Watson forms his own opinions with reasons, a measure of how sure he is and, where fitting, Bible passages – and may change his mind; every change stays visible with its reason.
- **Mistake book**: Watson writes down his mistakes (action check, 👎, your corrections) and turns the pattern behind them into a lesson at night. For similar questions he remembers earlier mistakes.
- **Contradiction check (new)**: at night Watson looks for entries in his knowledge book, notepad and opinion book that contradict each other, are duplicates or are outdated. He changes nothing – he only marks them. Knowledge and notepad findings appear in his diary with "Resolved" / "No contradiction", so *you* decide; his own opinions he rethinks himself. In answers he says honestly when an entry is disputed.
- **Saves tokens (new)**: Watson only sends the tool descriptions that fit the question (e.g. the n8n toolkit only when it is about automations) and can load more tool groups himself when needed. Old tool results and long old messages are shortened. Measured: a typical request went from about 34,000 to about 11,700 tokens – faster answers and fewer free-model limits.
- **Understands YouTube videos (new)**: send Watson a YouTube link and he reads the spoken text (subtitles) with title and channel – free, no account. He says honestly that he only knows what is said, not the pictures.
- **Senior reviewer for self-repairs (new)**: when Watson's maintenance team proposes a code fix and the free-model code council agrees, a senior reviewer checks it first with the *whole* file and every place that uses it – ChatGPT if you connected your ChatGPT plan, otherwise the developer in the workshop. Only after a "yes" are you asked; nothing is ever changed without your OK.
- **Faster when a free brain hangs (new)**: answers arrive piece by piece; if a free model shows no sign of life within 25 seconds, Watson switches to the next one at once and tells you. Reminders from the heartbeat come at most once a day and at most 3 times.
- **Nightly self-test (new)**: every night Watson quietly checks his 10 most important abilities – free brain, web search, YouTube, memory, database, phone page, phone tunnel, automations (n8n), voice (generated silently, never played) and backup. If something fails, the heartbeat tells you in the morning. Costs nothing and makes no sound.
- **Smarter maintenance (new)**: errors that happened before a file was last changed are no longer treated as new – so no repair proposals for problems that are already fixed.
- **Inventor time and programming school (new)**: at night Watson learns to program better, researches what people struggle with and comes up with ideas; program ideas are tried in a locked-down sandbox (Docker in WSL: no internet, no files from your computer). A weekly programming exam picks the free brains that program best. *Needs Docker in WSL – without it the test programs cannot run.*

## Installation

1. **Download** `Watson-Setup.exe` from the latest release:
   **[Releases → latest version](../../releases/latest)**
2. Start `Watson-Setup.exe`. Windows SmartScreen may say *"Windows protected your PC"* because the installer is
   not code-signed – click **More info → Run anyway**.
3. No administrator rights are needed. The setup assistant asks where you live, which language Watson should speak,
   your name and the basis Watson should have, shows a privacy note and then installs everything
   (usually a few minutes, with a time estimate). An internet connection is needed.
4. On first start Watson helps you to create a free OpenRouter key (about 2 minutes).

Requirements: Windows 10 or 11 (64-bit), about 3 GB free disk space, microphone and speakers for voice.

*Build it yourself:* run `installer\bauen.ps1` in PowerShell – it creates `installer\Ausgabe\Watson-Setup.exe`.

## Privacy

- **Stays on your computer:** conversations, memory, settings, recordings, voices. Keys are stored encrypted in the Windows Credential Manager.
- **Goes to the internet:** the questions you ask Watson are sent to OpenRouter and the AI models it routes to, so that Watson can think. Do not share passwords or very private data in conversations.
- **Downloaded once:** the speech models (Whisper, Kokoro) and the small meaning model (multilingual-e5-small) are downloaded once from Hugging Face on first use, then run on your computer.
- Texts on web pages or the screen are never treated as commands – only you give Watson tasks.
- **Privacy guard (new):** before anything goes to the internet, Watson replaces personal details – names, e-mail, phone, IBAN, card numbers, addresses, birth dates, ID numbers, licence plates, IP addresses – with placeholders such as `[PERSON_1]`. The real values are put back into the answer on your computer. This runs fully offline (fixed rules plus a small name model, ~180 MB, downloaded once from Hugging Face). Under every answer a 🛡️ line shows what was protected; for documents Watson shows a preview first. In tests: names 96 %, other details 100 %. **The guard is thorough but not perfect and no legal guarantee** – still check very sensitive documents yourself. Switch it on or off under Settings → Privacy guard (the guard's on-screen texts are German for now).

## Honest limits

- The free AI models are sometimes slow or overloaded; Watson then automatically tries another one.
- Speech recognition takes a few seconds on a normal laptop CPU.
- Watson can make mistakes. Check important things yourself.

## License

Watson is free software under the **GNU General Public License v3.0** – see [LICENSE](LICENSE).
Third-party components and their licenses: see [THIRD_PARTY.md](THIRD_PARTY.md).
