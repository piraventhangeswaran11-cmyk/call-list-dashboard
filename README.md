# Call list dashboard

A lookup page for the Sales Development team. A rep types an account ID (or a workspace name) and sees where that account sits in the Q3 call list: its rank out of 1,200, its score, its call band, and one line they can open the call with.

**Live page:** https://piraventhangeswaran11-cmyk.github.io/call-list-dashboard/

![Paying account lookup](paying-account-lookup.png)

*ACC-10722 is one of the 60 accounts that already pay, so the page tells the rep not to sell to it.*

## How it gets its numbers

The page doesn't store any data. When it opens, it reads the Call list tab of the ranked call list Google Sheet, so every rank, score, band and reason comes straight from the sheet. If the scoring changes, I update the sheet and the page follows.

If the sheet can't be reached, the page says so, and it won't tell a rep that an account "isn't in the list" until the data has actually loaded. If a row ever loads with a blank score or reason, it shows a warning.

## The 10 rep lookups

Daniel's team sent 10 lookups they'll run at the demo on 15 December. I ran each one on the live page and with `check_lookups.py`, and compared the result with the sheet.

| # | Rep types | Page showed | Sheet says | Result |
|---|---|---|---|---|
| 1 | `ACC-10001` | Reading List, #744, score 0, Not ready | #744, 0, Not ready | Pass |
| 2 | `ACC-10587` | Ops Wiki, #378, score 15, Not ready | #378, 15, Not ready | Pass |
| 3 | `ACC-11200` (last ID) | Side Project, #1058, score 0, Not ready | #1058, 0, Not ready | Pass |
| 4 | ` ACC-10342` (leading space) | Reading List, #842, score 0, Not ready | #842, 0, Not ready | Pass |
| 5 | `acc-10918` (lower case) | Class of 2027, #91, score 20, Not ready | #91, 20, Not ready | Pass |
| 6 | `ACC-11347` | "isn't in the Q3 call list, so it has no score" | Not in the sheet | Pass |
| 7 | Picks "Campus Clubs" by name | #74, score 20, Not ready, same card as typing the ID | #74, 20, Not ready | Pass |
| 8 | Top school account | Campus Clubs, #74, reason mentions 202 student sign-ups | #74, 20, Not ready | Differs, see below |
| 9 | Call now only, by rank | 29 accounts, #1 to #29, each with score and reason | 29 Call now accounts, ranks 1 to 29 | Pass |
| 10 | Paying account `ACC-10722` | Client Projects, #1141, score 100, Already paying, purple banner | #1141, 100, Already paying | Pass |

The script also checks all 1,200 account cards against their sheet rows, and checks that none has a blank score or reason.

## Working the Monday queue

![Sofia's Call now queue with two accounts called](queue-next-call.png)

Reps start working the Monday queue on 21 December, so the page has a "My queue" view. A rep picks a band and their name and gets their accounts in rank order. They tick an account once they've called it, and the "Next call" bar jumps to the highest-ranked account they haven't reached yet.

The ticks are saved in the rep's own browser with the date, so they survive a refresh. They don't write back to the sheet. That's on purpose: the sheet stays the one record of the scoring, and the page never edits it. Anything ticked during the demo on 15 December stays ticked, so reps should click "Clear called marks" before starting on the 21st.

Each rep who owns accounts can bookmark their own Call now queue:

| Rep | Their Call now queue |
|---|---|
| Daniel Okafor | [Open](https://piraventhangeswaran11-cmyk.github.io/call-list-dashboard/?band=Call+now&rep=Daniel+Okafor) |
| Ethan Brooks | [Open](https://piraventhangeswaran11-cmyk.github.io/call-list-dashboard/?band=Call+now&rep=Ethan+Brooks) |
| Sofia Marquez | [Open](https://piraventhangeswaran11-cmyk.github.io/call-list-dashboard/?band=Call+now&rep=Sofia+Marquez) |

Any other band works the same way: pick it in My queue and click "Copy link to this queue". A link with a rep or band that isn't in the list says so, instead of quietly showing someone else's accounts. `?id=ACC-10722` opens a single account.

## Decisions I made

**The page follows the sheet's bands, not the ones in the request note.** Daniel's note uses three bands: Call now 80+, Call this week 50+, Nurture below 50. The call list we agreed on uses Call now 85+, Call this week 70+, Nurture 50+, then Not ready, Do not contact and Already paying. A dashboard that disagrees with its own data would confuse reps more than help them.

**Lookup 8 doesn't match what the request expected.** The request expects the top school account to rank outside the top 100. In our list it's #74. Schools are capped at a score of 20, and some company accounts with very little activity score lower than that. The school is still in Not ready, with a reason telling the rep to route it to education, so it won't reach a sales call. Moving schools below every company account is a change to the ranking, not to this page, so I've flagged it rather than patching it here.

**Customer and opt-out accounts don't get a call script.** For Already paying and Do not contact accounts, the reason is labelled "Note for the rep" and comes with a banner, so nobody reads "hand to account management" out loud to a customer. Those queues also have no called ticks.

**Lookup is forgiving.** IDs pasted from emails often carry spaces, and reps type fast, so ` ACC-10342`, `acc-10342`, `ACC10342` and `10342` all find the same account. Typing a name that 82 workspaces share, like "Ops Wiki", lists all of them with rank, band and rep so the rep can pick the right one.

## How I built it

I wrote one prompt for Claude Code that set the data source and the rules first: read the sheet live, never hard-code a value, and use the sheet's band names, not the 80/50 cut-offs in the request note. Then it listed each of the 10 lookups by ID, with what the rep should see, and ended with checks Claude Code had to run and show me before handing anything back, including a screenshot. The prompt is in [PROMPT.md](PROMPT.md).

After the first version worked, I used it the way a rep would and asked for changes: the queue view, lookup by number alone, and the "Note for the rep" label. After Lauren's review I added the called ticks and the queue links.

Then I had the page tested by a separate pass that tried to break it. That caught two things I wouldn't have spotted by clicking around. If the sheet was slow to load, a rep typing an ID got "isn't in the Q3 call list" for a real account. And a mistyped queue link silently showed every rep's accounts. Both are fixed, and `check_lookups.py` reruns the 10 lookups, all 1,200 cards and the queue after every change.

## Files

- `index.html`: the whole page, a single file with no build step
- `check_lookups.py`: the check script (Playwright). Run `python check_lookups.py` to test against the live sheet
- `PROMPT.md`: the prompt used to build it, and the follow-up changes
- `paying-account-lookup.png`, `queue-next-call.png`: screenshots
