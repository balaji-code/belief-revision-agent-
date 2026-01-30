# ---------------------------------------------------------------------------
# REFLECT.PY — Daily learning journal that builds a long-term "understanding"
# ---------------------------------------------------------------------------
# This script lets you paste what you learned today. It uses an AI to:
#   1. Pull out the main insight from your notes
#   2. Compare it to what you already "understood" (saved from before)
#   3. If it really changes your understanding, it updates that saved model
# ---------------------------------------------------------------------------

from openai import OpenAI
from dotenv import load_dotenv
import json
from pathlib import Path

# Load environment variables (e.g. your OpenAI API key from a .env file)
load_dotenv()
# Create a client to talk to OpenAI's API
client = OpenAI()

# ----------- STEP 1: GET TODAY'S NOTES FROM YOU -----------
# Ask the user to type or paste what they learned (articles, videos, thoughts)
print("\nPaste what you learned today (articles, videos, thoughts).")
print("When done, press Enter twice:\n")

# Collect lines until the user enters a blank line (press Enter twice)
lines = []
while True:
    line = input()
    if line.strip() == "":
        break
    lines.append(line)

# Join all lines into one string — this is "what I learned today"
daily_notes = "\n".join(lines)

# If they didn't type anything, stop here
if not daily_notes.strip():
    print("No input provided. Stopping.")
    exit()

# ----------- STEP 2: LOAD YOUR PAST UNDERSTANDING (MEMORY) -----------
# We keep a file that stores your evolving "mental model" over time
BASE_DIR = Path(__file__).parent
memory_path = BASE_DIR / "memory" / "learning_models.json"

if memory_path.exists():
    # Read the file and parse it as a list of past understandings
    past_models = json.loads(memory_path.read_text())
else:
    # First time? Start with an empty list — no prior understanding yet
    past_models = []

# ----------- STEP 3: ASK AI TO EXTRACT ONE KEY INSIGHT -----------
# Send your notes to the AI and ask: "What's the single most important
# takeaway that could change how the user thinks about this?"
insight_prompt = f"""
You are a reflective mentor.

Here is what the user engaged with today:
{daily_notes}

Extract the SINGLE most important insight
ONLY IF it represents a genuinely new or counterintuitive understanding
that an educated adult might not already know.

If the content is commonly known, obvious, or foundational
(e.g., textbook-level ideas), say: NOTHING_NEW
Be concise (1–2 sentences).
If nothing is genuinely new, say: NOTHING_NEW
"""

insight = client.chat.completions.create(
    model="gpt-4.1-mini",
    messages=[{"role": "user", "content": insight_prompt}],
    temperature=0
).choices[0].message.content.strip()

# If the AI says there was nothing new, we're done — no need to update memory
if insight == "NOTHING_NEW":
    print("\nNo meaningful new learning today. Good to stop.")
    exit()

# ----------- STEP 4: DOES THIS INSIGHT *CHANGE* YOUR MODEL, OR JUST ADD DETAIL? -----------
# Compare today's insight to everything we've saved before.
# - CHANGE = it actually shifts how you understand the topic
# - DETAIL = it adds nuance but doesn't change the big picture
comparison_prompt = f"""
You are comparing today's insight to prior understanding.

Prior understanding:
{past_models}

Today's insight:
{insight}

Does this insight meaningfully CHANGE the user's understanding,
or does it merely add detail?

Reply with one word:
CHANGE or DETAIL
"""

decision = client.chat.completions.create(
    model="gpt-4.1-mini",
    messages=[{"role": "user", "content": comparison_prompt}],
    temperature=0
).choices[0].message.content.strip()

# If it's only detail, we don't update the long-term model — exit here
if decision == "DETAIL":
    print("\nThis adds detail but does not change understanding. No update needed.")
    exit()

# ----------- STEP 5: MERGE THE NEW INSIGHT INTO YOUR LONG-TERM UNDERSTANDING -----------
# Ask the AI to produce one updated "understanding" that blends the old model
# with the new insight (concise, no repetition)
update_prompt = f"""
You are helping a learner refine their understanding.

Previous understanding:
{past_models}

New insight:
{insight}

Produce an UPDATED understanding that integrates the new insight.
Do not repeat old wording. Be concise (3–5 sentences).
"""

updated_model = client.chat.completions.create(
    model="gpt-4.1-mini",
    messages=[{"role": "user", "content": update_prompt}],
    temperature=0
).choices[0].message.content.strip()
# ----------- EXPLAIN WHAT CHANGED -----------
change_prompt = f"""
You are helping a learner reflect.

Previous understanding:
{past_models}

Updated understanding:
{updated_model}

Explain CLEARLY what changed in the learner's thinking.
Use 2–3 bullet points.
Start each bullet with:
- Before:
- Now:
"""

change_explanation = client.chat.completions.create(
    model="gpt-4.1-mini",
    messages=[{"role": "user", "content": change_prompt}],
    temperature=0
).choices[0].message.content.strip()
# Append this new understanding to the list and save it back to the file
past_models.append(updated_model)
memory_path.parent.mkdir(parents=True, exist_ok=True)
memory_path.write_text(json.dumps(past_models, indent=2))

# ----------- STEP 6: SHOW THE UPDATED MODEL AND EXPLANATION -----------

print("\nUpdated understanding stored:\n")
print(updated_model)

print("\nWhat changed in your thinking today:\n")
print(change_explanation)