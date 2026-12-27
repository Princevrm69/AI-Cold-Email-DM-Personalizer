# AI Cold-Email & DM Personalizer

Built for **Buildathon 2026** at Central Lecture Hall, IIT Patna.  
**Theme:** Education & Campus Communities  

## Team
- **Solo:** Prince Verma (BS-MS AI & Cybersecurity, 3rd Sem, IIT Patna)

## Problem
As college students, we have to send a lot of cold emails and LinkedIn DMs — to professors for research, alumni for guidance, founders for internships, or companies for club sponsorships. Most of these get ignored because we either copy-paste generic templates or use ChatGPT and end up with long, robotic messages full of clichés. Plus, LinkedIn connection notes have a strict 300-character limit that's easy to mess up.

## What I Built
A simple web app where you paste your short intro/goal and the other person's bio or profile text. It gives you 4 ready-to-use things in one go:
- **2 Subject Lines** (short, no spammy words)
- **Cold Email** (under 100 words, straight to the point)
- **LinkedIn DM** (strictly under 300 characters, with a live counter)
- **3-Day Follow-up** (in case they don't reply)

It also includes a built-in **cliché checker** that flags words like *"hope this finds you well"* or *"thrilled"* so the message sounds like a real person wrote it.

## Tech Stack
- Python + Streamlit (UI)
- Gemini API (`google-genai`, `gemini-3.5-flash-lite`)
- Pydantic (to keep the output structured)
- `python-dotenv` (to load the API key safely from `.env`)

## Build Plan
1. **Setup & Prompt Design:** Create the repo, set up Streamlit + Gemini API, and define a Pydantic schema so the model always returns clean JSON (subjects, email, DM, follow-up).
2. **Core UI:** Build a clean top-to-bottom page — inputs on top (my bio, target's bio, goal, tone), multi-line generated cards below.
3. **Guardrails & Checks:** Enforce LinkedIn's 300-character limit with a live counter and add a cliché scanner to flag robotic lines.
4. **Testing & Demo Prep:** Add 3 sample campus profiles (professor, founder, alumni) for quick testing, fix edge cases, and verify everything runs smoothly.

## How to Run Locally
1. Install dependencies:
   ```bash
   pip install streamlit google-genai pydantic python-dotenv
