# Call List Dashboard – Q3 2026

A one-page dashboard where a Sales Development rep types an account ID (or picks a workspace name) and sees its rank out of 1,200, score out of 100, call band and the one-line reason to open the call.

**Live page:** https://piraventhangeswaran11-cmyk.github.io/call-list-dashboard/

## Where the numbers come from
Every value is read live, when the page opens, from the **Call list** tab of the ranked call list Google Sheet (shared as "anyone with the link can view"). Nothing is hard-coded, so the page updates whenever the sheet does.

## What it handles
- IDs with stray spaces, in lower case, or as the number only (` ACC-10342`, `acc-10918`, `10722`)
- **My queue:** pick a band and a rep to see that rep's accounts in rank order, so each rep can work their Monday queue
- Clicking any row in a list opens that account's card
- IDs not in the list (for example `ACC-11347`) show a plain "not in the Q3 call list" message
- All 1,200 accounts, including the last ID, `ACC-11200`
- Pick by workspace name from a searchable list
- **Show Call now accounts:** Call now only, sorted by rank, with score and reason
- **Top school account:** the highest-ranked `university` or `k12_school` workspace
- Already paying accounts show an "Already a customer" banner; Do not contact accounts show a red banner
- A warning if any row loads with a blank score or reason

## Bands
The page shows the sheet's bands exactly: Call now (85–100), Call this week (70–84), Nurture (50–69), Not ready (0–49 plus all personal and school workspaces), Do not contact, Already paying.

## Main prompt (summary)
Build a single index.html for GitHub Pages that loads the call list sheet's CSV export, never hard-codes a value, trims and upper-cases ID input, shows a not-found message, offers pick-by-name, a Call now filter, a top-school view and a paying-account banner, then checks the 10 rep lookups against the sheet before handing back.
