# Interview Demo Cheat Sheet — AI Code Reviewer

## Before the call (do this 10 minutes early, alone, not live)
1. Open VS Code → File → Open Folder → `ai-code-reviewer` folder
2. Open a terminal (Terminal → New Terminal)
3. Run the command below ONCE to make sure it works and your API key is valid
4. Leave that VS Code window open in the background (don't close it)
5. Open a browser tab to: https://github.com/SameekshaGopawar/ai-ml-tutor-chatbot/pull/1
   (leave this tab open too, in the background)
6. Have your Loom video link ready in a third tab, just in case

## The one command to run live
Type this exactly, in the terminal, in the `ai-code-reviewer` folder:

```
python -m ai_code_reviewer.cli sample_code/iris_logistic_regression.py --review
```

## What to say while it runs (~10 sec delay)
"This runs three static analyzers first, then sends the code plus their
findings to GPT-4o, which writes the actual review."

## What to point at once it finishes
Look for the line starting with `[CRITICAL]` about the hardcoded API key.
Say: "This is a hardcoded secret key I put in on purpose to test it — a real
security mistake — and it caught it, explained why it's risky, and suggested
using environment variables instead."

## Then switch to the browser tab
Point at the `github-actions` bot comment on the PR. Say:
"This is the same pipeline, but running automatically — it reviews every
pull request on my other project and posts a comment, no one has to run it
by hand."

---

## IF SOMETHING BREAKS LIVE — don't panic, do this:

**If the terminal shows an error instead of a review:**
Say out loud, calmly: "Looks like something's off with the live demo — let
me show you a recording instead," and switch to your Loom video link.
This is completely normal and interviewers respect it far more than
watching you panic-debug.

**If you don't want to troubleshoot live at all:**
You don't have to run anything live. It's equally valid to say up front:
"I have a short recording of it running, let me show you that" and just
play the Loom video the whole time. Nobody requires a live demo — a good
recording is a legitimate, professional choice.

**Common error and fix, if you want to try:**
If it says `No module named 'ai_code_reviewer'`, type this first, then
re-run the review command:
```
cd C:\Users\Sameeksha\Documents\ai-code-reviewer
.\venv\Scripts\Activate.ps1
```
