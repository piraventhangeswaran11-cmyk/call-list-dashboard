# Call list dashboard

A lookup page for the Sales Development team. A rep types an account ID (or a workspace name) and sees where that account sits in the Q3 call list: its rank out of 1,200, its score, its call band, and one line they can open the call with.

**Live page:** https://piraventhangeswaran11-cmyk.github.io/call-list-dashboard/

![Paying account lookup on the live page](paying-account-lookup.png)

*ACC-10722 is one of the 60 accounts that already pay, so the page tells the rep not to sell to it.*

## How it gets its numbers

The page doesn't store any data. When it opens, it reads the Call list tab of the ranked call list Google Sheet, so every rank, score, band and reason comes straight from the sheet. If the scoring changes, I update the sheet and the page follows. Nobody has to retype a number, so nobody can mistype one.

If the sheet can't be reached, the page says so instead of showing an empty list. If a row ever loads with a blank score or reason, it shows a warning.

## The 10 rep lookups, checked on the live page

Daniel's team sent 10 lookups they'll run at the demo on 15 December. I ran each one on the live page and compared the result with the sheet.

| # | Rep types | Page showed | Sheet says | Result |
|---|---|---|---|---|
| 1 | `ACC-10001` | Reading List, #744, score 0, Not ready | #744, 0, Not ready | Pass |
| 2 | `ACC-10587` | Ops Wiki, #378, score 15, Not ready | #378, 15, Not ready | Pass |
| 3 | `ACC-11200` (last ID) | Side Project, #1058, score 0, Not ready | #1058, 0, Not ready | Pass |
| 4 | ` ACC-10342` (leading space) | Reading List, #842, score 0, Not ready | #842, 0, Not ready | Pass |
| 5 | `acc-10918` (lower case) | Class of 2027, #91, score 20, Not ready | #91, 20, Not ready | Pass |
| 6 | `ACC-11347` | "isn't in the Q3 call list, so it has no score" | Not in the sheet | Pass |
| 7 | Picks "Campus Clubs" by name | #74, score 20, Not ready, same card as typing the ID | #74, 20, Not ready | Pass |
| 8 | Top school account | Campus Clubs, #74, reason mentions 202 student sign-ups | #74, 20, Not ready | Pass, see note |
| 9 | Call now only, by rank | 29 accounts, #1 to #29, each with score and reason | 29 Call now accounts, ranks 1 to 29 | Pass |
| 10 | Paying account `ACC-10722` | Client Projects, #1141, score 100, Already paying, purple banner | #1141, 100, Already paying | Pass |

All 1,200 rows load with no blank score or reason.

## Decisions I made

**The page follows the sheet's bands, not the ones in the request note.** Daniel's note describes three bands at 80 and 50. The call list we agreed on uses Call now 85+, Call this week 70+, Nurture 50+, then Not ready, Do not contact and Already paying. A dashboard that disagrees with its own data would confuse reps more than help them, so the page uses the sheet's labels exactly.

**Lookup 8 doesn't fully match what the request expected.** The request expects the top school account to rank outside the top 100. In our list it's #74: schools are capped at a score of 20, and some company accounts with very little activity score lower than that. The school is still in Not ready with a reason telling the rep to route it to education, so it won't reach a sales call. Moving schools below every company account is a change to the ranking, not to this page, so I've flagged it rather than patching it here.

**I added a "My queue" view.** It wasn't one of the 10 requests, but reps start working the Monday queue on 21 December. Each rep picks a band and their own name and gets their accounts in rank order, instead of scrolling through 1,200.

**Customer and opt-out accounts don't get a call script.** For Already paying and Do not contact accounts, the reason is labelled "Note for the rep" and comes with a banner, so nobody reads "hand to account management" out loud to a customer.

**Lookup is forgiving.** IDs pasted from emails often carry spaces, and reps type fast, so `ACC-10342`, ` acc-10342`, `ACC10342` and `10342` all find the same account.

## How I built it

I wrote one prompt for Claude Code that set the data source and the rules first: read the sheet live, never hard-code a value, use the sheet's band names. Then it covered each of the 10 lookups and ended with checks to run before handing anything back. The full prompt is in [PROMPT.md](PROMPT.md).

After the first version worked, I used it like a rep would and changed three things. I added the queue view, made the lookup accept the number on its own, and relabelled the reason on customer and opt-out accounts. Then I reran all 10 lookups on the live page.

## Files

- `index.html`: the whole page, a single file with no build step
- `PROMPT.md`: the prompt used to build it
- `paying-account-lookup.png`: the paying account lookup on the live page
