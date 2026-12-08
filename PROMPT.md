# Prompt used to build the dashboard

The first prompt below is word for word. The follow-up changes at the bottom are summarised.

---

Build a one-page call list dashboard for our Sales Development reps, as a single index.html in a new GitHub repo that runs on GitHub Pages.

**Data:** load the Call list tab of our ranked call list Google Sheet when the page opens, from its CSV export link:
https://docs.google.com/spreadsheets/d/1H9vqLVXUaT2BrqNIBWfYseCRvuvPppzaH6l1Hznn7p8/gviz/tq?tqx=out:csv&sheet=Call%20list

Never type or hard-code any rank, score, band or reason. Every value shown must come from that sheet, so the page updates when the sheet does. If the sheet fails to load, show a clear error.

**Lookup:** a search box for an account ID. Trim spaces and ignore case, so ' ACC-10342' and 'acc-10918' find the same account as the clean ID. Show the account ID, workspace name, rank out of 1,200, score out of 100, call band and the one-line reason. If the ID isn't in the list, show 'This account isn't in the Q3 call list, so it has no score.' Never show a crash or a blank page.

**Pick by name:** a searchable dropdown of all 1,200 accounts by workspace name and ID. Picking one shows the same card as typing its ID.

**Bands:** use the sheet's call_band values exactly: Call now, Call this week, Nurture, Not ready, Do not contact, Already paying. Give each band its own colour. Already paying gets a clear 'Already a customer: hand to account management, don't sell' banner. Do not contact gets a red 'Do not contact' banner.

**Views:**
- a Call now filter showing only Call now accounts, sorted by rank from 1 down, with score and reason
- a 'Top school account' button that shows the highest-ranked account with domain_type university or k12_school

**Checks before you hand it back:**
- the page loads all 1,200 rows with no blank score or reason
- each of these lookups matches its sheet row: ACC-10001, ACC-10587, ACC-11200, ' ACC-10342', 'acc-10918', ACC-11347 (not found), the Call now filter, the top school, and one Already paying account
- show me a screenshot of a paying account lookup

Then push it to GitHub, turn on Pages, and give me the repo link and the live page link.

---

## Follow-up changes

After trying the first version the way a rep would, I asked for:

1. A "My queue" filter by band and rep owner, so each rep can work their own accounts in rank order from the Monday queue.
2. Lookup that also accepts the number on its own (`10722`) and IDs without the hyphen (`ACC10722`).
3. For Already paying and Do not contact accounts, label the reason "Note for the rep (not a call script)", so nobody reads it out to a customer.

After Lauren's review, two more:

4. In My queue, let a rep tick an account as called (saved in their browser, with the date). Show a "Next call" bar that always points at the highest-ranked account they haven't ticked. Don't write anything back to the sheet. Only Call now, Call this week and Nurture get ticks, never Do not contact or Already paying.
5. Make each queue bookmarkable: `?band=Call+now&rep=Sofia+Marquez` opens straight to that rep's queue, and a "Copy link to this queue" button gives the rep their link.

After testing that tried to break it:

6. Never say an account "isn't in the list" before the sheet has loaded. Show a loading message instead.
7. If a queue link names a rep or band that isn't in the list, say so. Don't fall back to everyone's queue.
8. Date the called ticks by the rep's local clock, not UTC.
9. When a typed name matches several workspaces, list them all with rank, band and rep.
10. Add `check_lookups.py`, which reruns the 10 lookups, all 1,200 cards and the queue against the sheet.
