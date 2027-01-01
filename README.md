# NetBotStud – A Localized LLM Offline Chatbot Assistant for Network Engineering

*Formerly StudyPYBot.*

NetBotStud is an AI-powered educational assistant that helps beginners learn **network engineering** through guided, step-by-step tutoring and hands-on practice. Unlike general-purpose AI tools, it focuses on structured learning: understanding how networks work, practising real device commands, and learning from mistakes instead of simply receiving direct answers.

It began as StudyPYBot, a Python tutor, and grew into a full learning environment. Python is still included, both as a second course and as the language used for network automation exercises.

Developed as part of the Integrative Programming and Technology course at the University of Makati, the system integrates Natural Language Processing (NLP), locally deployed language models, a built-in Cisco IOS-style command-line simulator, and a user-friendly dashboard. Everything runs on the learner's own computer, so it works without an internet connection after the first model download.

## Screenshots

*Earlier StudyPYBot version:*

<img width="1857" height="1078" alt="image" src="https://github.com/user-attachments/assets/f7b69fc8-4e4c-4eac-b018-c36e57af7e19" />
<img width="1857" height="1078" alt="image" src="https://github.com/user-attachments/assets/91393002-adff-4557-aeaf-0bf14119be63" />


## Features

### Learn
- **AI networking tutor** running on a local language model, with replies that stream in as they are written
- **Built-in knowledge base** of 42 networking concepts (OSI, TCP/IP, IP addressing, subnetting, VLANs, routing, OSPF, BGP, NAT, ACLs and more) that answers common questions instantly, and doubles as study cards
- **Answers grounded in your own material:** the bot searches your notes, study cards, snippets, lessons and practice solutions, passes the best matches to the model, and shows clickable "From your material" chips under the answer
- **Tutor modes and levels:** Explain, Quiz me, Debug helper and Code review, each at Beginner, Intermediate or Advanced level
- **One-click follow-ups:** Explain simpler, Show an example, Quiz me
- **Study cards and quizzes** with progress tracking, where correct quiz answers count toward the cards you have learned
- **Learning path** of short lessons that open straight in the playground

### Practice
- **9 CLI labs** on a simulated Cisco IOS router or switch: name and secure a router, configure interfaces, static routes, VLANs, a switch management address, console passwords, a standard ACL and basic OSPF. Each lab checks the final configuration and shows the device output.
- **Subnet drill:** endless random subnetting questions (network and broadcast addresses, first and last host, usable hosts, masks, prefix length, same-subnet, subnet count) with explanations. Get 10 right in a row to master it.
- **6 Python challenges for networking:** usable hosts, mask to prefix, network address, same subnet, private address, and parsing `show ip interface brief` output
- Hints, reference solutions and an **Ask the bot for help** link that sends your attempt to the bot in Debug mode

### Tools
- **Command reference panel** with 215 networking commands (154 Cisco IOS, 30 Linux, 23 Windows, 8 Python). Search, filter by platform or category, copy an example, insert it into a lab, or ask the bot to explain it. Each IOS entry says whether it works in the lab simulator.
- **Python playground** that runs code in a separate process with a time limit, with an **Explain error** button and a step-by-step **Visualizer** that shows variables changing line by line
- **My snippets** for saving code, and **Notes** with tags, sorting and one-click conversion into study cards
- **Focus timer** (25 minutes) with a recap of what you did

### Track your progress
- Daily goal, study streak and an activity heatmap
- **Mistake journal** that records the errors you repeat and points you to practice for them
- **Up next** recommendation and badges on the sidebar tabs
- **Weekly report** you can copy or export as Markdown

### Organise and personalise
- Conversations with automatic titles and topic tags, pinning, renaming, and delete with undo
- Search across chats, notes, cards and snippets, including `#tag` filters
- **Switch AI model** from a dropdown, and **switch course** (Network Engineering or Python) in Settings
- Light theme with a green accent by default, plus dark mode, other accent colours and a font size setting
- **Back up and restore** your data as a zip file, and a keyboard shortcuts sheet
- Privacy-focused: no external API dependency

## Technologies Used

### Frontend
- Python Tkinter
- Custom UI components (rounded cards, dropdowns, docked panels)
- Multi-threading for responsiveness

### Backend
- Python 3.10+ (developed and tested on 3.12)
- PyTorch and Hugging Face Transformers for local models
- Selectable models: TinyLlama-1.1B, Qwen2.5-Coder 0.5B, Qwen2.5-Coder 1.5B and Qwen2.5 1.5B Instruct
- JSON-based knowledge base and data storage
- MVC (Model-View-Controller) architecture

### Concepts & Techniques
- Natural Language Processing (NLP)
- Local LLM deployment and streaming generation
- Retrieval of the learner's own material to ground answers
- Rule-based command-line simulation with mode handling and abbreviations
- Asynchronous processing
- CRUD-based data persistence
- Optional LoRA fine-tuning

## System Architecture

NetBotStud follows the **MVC (Model-View-Controller)** architecture:

- **Model** → AI processing and tokenization, the knowledge base, retrieval, the CLI simulator, the command reference, and the practice content
- **View** → The dashboard interface (chat, study, code, practice, notes and the command panel)
- **Controller** → Manages interaction between the interface, the knowledge base and the AI model

Subject matter is organised into **courses** (`app/courses.py`). A course bundles the name, model instructions, suggestion tiles, lessons, examples, knowledge base, tags and practice set. Network Engineering is the default, and Python is the second course.

### Project structure

```
ai-chatbot/
├─ main.py
├─ requirements.txt
├─ ai/
│  ├─ model.py              # loads models, builds prompts, streams answers
│  ├─ model_catalog.py      # the model list and the saved choice
│  └─ error_explainer.py    # plain-language explanations of Python errors
├─ app/
│  ├─ controller.py         # routes a question: knowledge base first, then the model
│  ├─ courses.py            # course definitions and the app name
│  ├─ net_content.py        # CLI labs, Python challenges, subnet drill
│  ├─ netlab.py             # the IOS-style command-line simulator
│  ├─ subnet_drill.py       # random subnetting questions
│  ├─ commands.py           # the command reference data
│  ├─ knowledge.py          # finds your own material for a question
│  ├─ practice.py, mistakes.py, library.py, tutor_modes.py,
│  │  tracer.py, followups.py
├─ gui/                     # all screens and panels
├─ memory/                  # chat storage
├─ packs/
│  └─ network/config.json   # the networking knowledge base
├─ train/                   # optional fine-tuning scripts
├─ data/                    # your chats, notes, cards, progress (created at run time)
└─ docs/
```

## Getting Started

### Requirements
- Python 3.10 or newer, with Tkinter (included with the standard Python installer for Windows and macOS; on Linux install `python3-tk`)
- Enough RAM for the model you choose (see the table below). 8 GB works for the smaller models, and 16 GB is comfortable for all of them.
- An internet connection **once**, to download a model the first time you use it

### Installation

```bash
python -m venv .venv
.venv\Scripts\activate          # on macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

Run the app from the project folder, because the data and course paths are relative to it.

`requirements.txt` contains:

```
torch
transformers
accelerate
pillow
```

Pillow is used for the logo and the optional glass surface style. It has been tested with torch 2.16, transformers 5.27, accelerate 1.16 and pillow 13.

### Choosing an AI model

Click the status pill at the top (or the model chip above your profile) to switch models. Sizes are approximate.

| Model | Download | RAM | Best for |
|---|---|---|---|
| TinyLlama 1.1B Chat | 2.2 GB | about 4.5 GB | Fast and light, weakest answers |
| Qwen2.5-Coder 0.5B | 1 GB | about 2 GB | Very small and fast |
| Qwen2.5-Coder 1.5B | 3.1 GB | about 3.5 GB | Code, and the recommended choice |
| Qwen2.5 1.5B Instruct | 3.1 GB | about 3.5 GB | Plain-language explanations |

Your choice is remembered. A model you fine-tune yourself appears in the same list as **My trained model**.

## How It Works

1. The user asks a networking question.
2. The Logic Router checks the local knowledge base first, so common concepts are answered instantly.
3. Otherwise the app searches the learner's own notes, cards, snippets and lessons for reference material.
4. The selected local model generates a guided explanation, using the recent messages of that conversation and the chosen tutor mode and level.
5. Sources are shown under the answer, and the conversation is saved locally as JSON for review and progress tracking.

## Practice Labs and the Simulator

The lab simulator models **one Cisco IOS-style device at a time**. It understands command abbreviations (`conf t`, `int g0/0`), the mode prompts (`Router>`, `Router#`, `Router(config-if)#`), and common error messages, with about 25 frequently used commands. After you press **Check**, it compares the resulting configuration with the lab's requirements and shows a tick or cross for each.

It is a **practice console, not a network simulator like Cisco Packet Tracer**:

- There is no topology canvas, and devices do not talk to each other, so `ping` between devices, OSPF neighbours and DHCP leases are not simulated.
- It checks that the configuration is correct, not that traffic would actually flow.
- Only part of the IOS command set is supported. The command reference marks each entry as "Works in the lab simulator" or "Reference only".

## Keyboard Shortcuts

| Keys | Action |
|---|---|
| Enter / Shift+Enter | Send a message / new line |
| Up arrow | Bring back your last message |
| Ctrl+P | Command palette |
| Ctrl+N | New chat |
| Ctrl+K | Search chats |
| Ctrl+L | Command reference panel |
| Ctrl+Enter | Run code or check a practice answer |
| Alt+Left / Alt+Right | Step through the Visualizer |
| Esc | Exit the Visualizer or clear the search |
| Space / Enter / Left (on a card) | Reveal / mark learned / review again |

## Customising

- **App name:** change `APP_NAME` in `app/courses.py`.
- **Knowledge base:** edit `packs/network/config.json` and add entries under `concepts`. They become instant answers and study cards.
- **New labs and challenges:** add them to `app/net_content.py`.
- **Accent colour, theme and surface:** Settings, or the defaults at the top of `gui/main_window.py`.
- **Switch course:** Settings, then Course, then restart the app. Your chats, notes and progress are kept.

### Optional: fine-tuning a model

`train/build_dataset.py` turns your checked material (knowledge base, notes, cards and practice solutions) into training data, and `train/train_lora.py` fine-tunes a small model with LoRA (`pip install peft`). Fine-tuning mainly teaches style and format, not new facts, so adding your own checked question-and-answer pairs to `data/extra_train.jsonl` matters more than the number of training runs.

## Data and Privacy

Everything is stored in the `data/` folder on the learner's computer: chats, notes, cards, snippets, progress and settings. No external API is used. The only time the app goes online is to download a model the first time you select it. **Settings → Back up my data** saves everything to a zip file.

The playground runs code in a separate Python process with a 10-second limit. This is **not a security sandbox**, so only run code you trust.

## Project Objectives

The project aims to:

- Improve beginner understanding of networking fundamentals: addressing, subnetting, routing, switching and security
- Build hands-on skills with device commands and network scripting
- Encourage logical thinking and troubleshooting
- Reduce dependency on direct-answer AI systems
- Provide an accessible offline learning tool
- Enhance student engagement through interactive tutoring, practice and progress tracking

## Testing & Evaluation

The system underwent several testing phases:

### Alpha Testing
- CPU and RAM optimization
- Response speed evaluation

### Beta Testing
- Python logic and debugging scenarios
- Specialist instruction verification

### UI/UX Testing
- Sidebar responsiveness
- Theme consistency
- Animation behavior
- Cursor visibility fixes

## Sample Functionalities

- Explaining networking concepts step by step
- Practising IOS configuration on a simulated router or switch
- Subnetting drills with instant feedback
- Debugging support for Python network scripts
- Guided quizzes and study cards
- Session history, mistake tracking and weekly reports

## Limitations

- Small local models can give incomplete or wrong answers. The built-in knowledge base is hand-written and is checked first, but important facts should still be verified against course materials.
- The CLI simulator covers a subset of Cisco IOS on a single device. See **Practice Labs and the Simulator**.
- The app was developed and tested mainly on Windows.

## Related Research Support

The development of NetBotStud is supported by studies highlighting the effectiveness of AI chatbots in education, particularly in:

- Student engagement
- Programming comprehension
- Real-time feedback
- Personalized learning experiences

The project also addresses common concerns regarding:
- Output inconsistency
- Overreliance on AI
- Accessibility limitations
- Ethical AI usage

## Future Improvements

Possible future enhancements include:

- A topology canvas with several connected devices, and working `ping` and `traceroute` between them
- More simulated IOS commands (DHCP pools, NAT, EtherChannel, STP) and more labs
- Advanced fine-tuned LLM integration
- Intermediate and advanced networking courses, such as CCNP topics
- Mobile and web application versions
- Improved contextual understanding
- Expanded educational knowledge base

## Developers

Presented by:

- Drahcyer Andrew Molina **(Lead Researcher)**
- Vanrey G. Magalong **(Full Stack Developer & Project Manager)**
- Julian Carl Villanueva **(Lead QA)**

## Academic Information

**University of Makati**  
J.P. Rizal Extension, West Rembo, Taguig, Metro Manila

**Course:** Integrative Programming and Technology  
**Project Title:** NetBotStud (formerly StudyPYBot) – A Localized LLM Chatbot Assistant  
**Presentation Date:** May 15, 2026

## License

This project is intended for educational and academic purposes only.

## Contact

For inquiries, suggestions, or collaboration opportunities, please contact the project developers through their academic institution.
