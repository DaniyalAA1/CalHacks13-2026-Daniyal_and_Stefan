
# OneAI — demo script

Recording target: **2:50**. Hard limit is 3:00 with 2:00 Q&A. Judges score Functionality on "a live demo that runs smoothly" — so pre-open every tab before you hit record.

## Before you record

- [ ] `oneai-dashboard.html` open in a browser tab, **already loaded**, Daniyal persona selected
- [ ] The run share page open in a second tab: https://agent.creao.ai/share/754261b437da072d9a5fd144ffd56912
- [ ] Gmail tab open on the real NVIDIA thread (optional, for credibility)
- [ ] Zoom the dashboard to 90% so three columns fit on screen
- [ ] Close Slack, notifications, and anything with your email visible

---

## 0:00 – 0:20 · The cost of the problem

> "My Gmail has twenty-six thousand messages in it. In the last two weeks, one hundred and fourteen of them were things I might need to act on. I opened them all, and about twenty actually mattered.
>
> This is OneAI. It reads every platform I check, and tells me the twenty."

**On screen:** dashboard, today tab. Let the number **114** land before you talk over it.

## 0:20 – 0:50 · What it did with them

> "One hundred and fourteen items in. Ten were duplicates of each other — the same HackIllinois deadline arriving in Slack and on GitHub. Five I couldn't act on at all: PhD-only roles, an expired deadline, a commission-only sales job.
>
> Seventy-nine were real but not for me. So: twenty rows, ranked, each with the reason it's here."

**On screen:** read three rows out loud — UROP 86 "Apply", Jane Street tech talk 84.4 "RSVP / show up", NVIDIA application receipt 75.7 "Track application".

## 0:50 – 1:15 · The decision that makes it defensible

Click into a row's **scoring** disclosure.

> "Every row can explain itself: interest, value, urgency, freshness, trust, career. But the important part is what happened *before* scoring.
>
> Filters run first. Here's the item that scored fifty-eight — a graduate-only quantum internship. It's fresh, it's paid, it's AI. A normal feed puts that near the top of my morning. OneAI cut it before it was ever ranked, because I'm a freshman."

**On screen:** Suppressed tab, point at the shadow score and the `audience_mismatch` rule.

## 1:15 – 1:55 · The personalization proof — the money shot

> "Same one hundred fourteen items. Same engine. Different person."

Click **Maya** (pre-med sophomore).

> "Maya's top item is the same research job. But HackIllinois — my number three — is *hard-suppressed* for her, because she told OneAI she doesn't want hackathons. She sees three items. I see twenty.
>
> That's what personalized means here. Not a different colour scheme. A different answer to the same inbox."

Then click **Stefan** for two seconds: "and the founder persona puts the Microsoft recruiter mail first." Move on quickly.

## 1:55 – 2:20 · It's an agent, not a script

Switch to the run share page.

> "This whole thing runs as a CREAO agent — agent ID and run link are in the README. It's read-only by design: it can read your Gmail, Slack, Outlook and GitHub, and it cannot send, reply, archive or label anything. There is no button in this product that acts on your behalf.
>
> That was deliberate. The hard part of information overload is judgment, not errands."

## 2:20 – 2:50 · Who else needs this

> "Every student has this exact problem, and it gets worse every year. The same engine runs for a pre-med hunting clinical hours, a junior hunting research, or a new grad hunting anything.
>
> OneAI. One dashboard. Ranked for you, read-only, and it tells you what it hid and why."

End on the dashboard, not on your face.

---

## Q&A prep — the five questions you will get

**"Isn't this just a filter?"**
"A filter needs you to know your query. You don't know that a Siebel corporate event is relevant to you until you know it exists. This runs the judgment pass you'd otherwise do manually, on items you never knew to search for. And it shows its work — every cut has a reason and a shadow score."

**"How do you know the ranking is right?"**
"We don't yet — that's the honest answer. Today it's six weighted signals and a profile. The next version learns from thumbs-up/down on rows. What we can defend now is the ordering of operations: it never ranks something you're ineligible for, which is the failure mode of every keyword feed."

**"What's actually live?"**
"Gmail and GitHub, live, in the recorded run — one hundred items and one. Slack and Outlook aren't authorized in that workspace yet, so those rows are labelled seed, on every row and in the footer. We didn't want a demo that lies about its data."

**"Why read-only?"**
"Because an assistant that can send is one you have to supervise. The value is deciding what deserves attention. Adding send is easy; earning trust is not."

**"Can't I do this with a Gmail filter?"**
"A Gmail filter can't see Slack, Discord, Handshake, LinkedIn or a GitHub issue. The whole problem is that the signal is spread across eight platforms with eight different ideas of what 'important' means."

## Failure modes on the day

- **If the dashboard won't load:** narrate from the run share page instead — it has the top five, the counts, and the suppression list.
- **If asked for a live run:** the agent takes ~2 minutes on 114 items. Say so and show the recorded run rather than stalling.
- **Never claim Slack or Outlook are live.** If a judge catches one overstated data claim, every other claim becomes suspect.
