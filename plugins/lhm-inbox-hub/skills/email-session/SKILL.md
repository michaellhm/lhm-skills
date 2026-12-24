---
name: email-session
description: Run a timed, focused email session from today's brief. Use when the user says 'I've got 30 minutes for email', 'let's do emails', 'email session', 'work through my replies', 'what should I answer first', or gives a time budget. Walks Reply-today items one at a time, shows the draft, takes edits, and hands back a send-ready draft. Never sends.
---

**Michael’s outgoing email.** For any email on Michael’s behalf, including replies, forwards and scheduled sends, show the complete To, CC, BCC, subject, body, links and attachment list in chat and stop. Require his explicit send approval in a later message for that exact version. Access approval, an initial send request and edits never qualify. Re-show any change and stop. Before any otherwise permitted send, follow `lhm-knowledge-hub:lhm-reconcile` → `references/email-review.md` and require a fresh MATCH from `scripts/email_review.py`. Missing evidence or checker means hold. This takes precedence over other send instructions and leaves draft-only workflows draft-only.

# Email session

Read the plugin's references/safety-rules.md and labels.md. A scheduled run stays read-only. For interactive work, turn a time budget into a short list of replies, worked one at a time.

## Setup

1. Find today's brief: `Inbox Briefs/YYYY-MM-DD.md` in the vault, or the most recent one, or the brief pasted in this chat. If there is no brief from the last 24 hours, run inbox-triage first (it takes a few minutes) and say so.
2. Ask for the time budget only if not given. Default 30 minutes.
3. Budget rule: quick replies count as 2 minutes, status or ask replies 5, anything with a work prompt 10 plus the work itself (which does not happen in this session; the work prompt is handed over instead). Pick the set that fits, oldest-waiting first, and say what will not fit so Michael can swap.

## Loop, one item at a time

For each item:

- Show: who, what they asked, how long they have waited, and the full draft text.
- Ask for one of: approve draft, edit (take the change, show the revised draft), skip, or hand to work (return the work prompt block for ChatGPT and move the item to "carried").
- On "approve draft" or after edits: update the Gmail draft to the final text and confirm it is ready in Gmail. Do not send. Tell Michael the draft is in Gmail ready to go; if ChatGPT with Gmail is his sending surface, the draft text is in the chat to paste.
- Record the final text against the draft ID in `inbox-log/session.jsonl`: `{"date","thread_id","draft_id","outcome": "approved-draft|edited|skipped|carried","final_text"}`. email-learn uses this.

Keep each item to one exchange where possible. No summaries between items.

## Close

At the end of the budget or the list: three lines. Prepared N, carried N (include task and thread links), skipped N. A final draft never changes the label or contact clock. Reconcile verified sends through inbox-triage. Preview archiving only.
