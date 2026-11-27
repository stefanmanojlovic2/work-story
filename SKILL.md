---
name: work-story
description: "Writes up a chat or a piece of work the way the best startup blogs write about their own work: what happened, why it mattered and what we learned, with the takeaways. Use whenever the user asks what a chat did or for a write-up, summary, recap or retelling of a chat, a project or a day's work. Also use it for the story of something we made and for LinkedIn, Substack or Notion versions of one. Not for changelogs or PR descriptions."
---

# Work story

A write-up of something we did: what happened, why it mattered and what we learned, with the takeaways. It's written the way the best startup blogs tell the story of their own work, for someone outside the company who has never heard of it. A LinkedIn post, a Substack piece or a Notion page gets cut from the write-up afterwards, never written instead of it. The draft stays in the chat.

## Steps
1. **Gather what happened** from the chat, anything that went out (like Slack messages or emails) and the files the user points at. Facts, numbers and quotes come only from those, each quote exactly as written. A private thread, like an HR 1:1, never gets a write-up.
2. **Find the point before writing.** Both halves come from the thread, never from a guess.
   - **The reader** is someone outside the company with the problem the thread solved, taken from its first message.
   - **The argument** is the thread owner's own strongest take, in their words.
3. **Pick its template** from the five below and follow it. Read the approved openings in `references/` too.
4. **Size it to the work.**
   - **Quick:** one thing made or fixed in a short chat. The opening and two or three short sections, about 100 to 300 words. What we learned can go.
   - **Piece:** a few things made or a message or two sent. Three to five sections, about 250 to 650 words.
   - **Project:** many people, several messages or more than a day. 450 words or more.
5. **Write it** in the layout below, with capitals, full punctuation and sentence-case headings. The takes come from whoever owns the thread.
6. **Check it** with the two commands under Checks. Run `checks.py` until it passes. Run `read_aloud.py` twice at most: fix every flag from the first read, run it once more and fix what that read flags too. Put anything you leave in the notes. After feedback, check it the same way and fix every flag, even in lines nobody flagged.
7. **Give it in the chat, write-up first.** The reply opens with the title. Below a `---` line go the reader and the argument, each with the line from the thread it came from, then Where the files are, then answers to the user's questions, what changed and what the checks found, in a few lines. Save it or put it anywhere else only when the user says, where they say.

## The five templates
Each kind of work has a template to follow.
- **A hunch checked with data or a campaign:** what you believed, how you checked it and the stakes, then the honest result and what you'd do differently.
- **A build that went through versions:** one section per version, named by what changed, with its numbers and what went wrong.
- **Decisions:** each decision with its reason, an honest line on who it won't suit, then the lessons.
- **An announcement:** what shipped in one line, the results as headings and the bad news said straight.
- **A memo with numbers:** what annoys you, the objection in the reader's words, the numbers, then a question.

## The layout
- **Title:** what happened and its point, in sentence case. A number or an aside in brackets is fine: "What actually drove our signup growth (I was mostly right)".
- **The opening:** the owner's take and what was at stake, then what we did and what came of it, with a number. Two short paragraphs at most and no label. Never the punchiest detail on its own, what the company does or a date.
- **What happened:** the arc the owner lived, from what it started as to what it became, in its template. Headings name this write-up's own beats, so the title and headings alone tell it: "Lost deals are basically a cheat code", never "Why We Did It". A build that went through versions is told as versions, each named by what changed, never by the day.
- **What we sent:** when messages went out, the ones most people got, word for word in quotes, with a line on who got them. One-off versions for one person stay out.
- **How it's going:** the honest result, including "we don't know yet".
- **What we learned:** the takeaways. Three points for the reader, each tied to something that happened here, in plain sentences with no bold or slogans. Never general advice.
- **No TL;DR,** since the headings are the skim version, **and no angles for content.**
- **Where the files are** goes below the `---` line with the notes.

## How it reads
- **Someone is telling it, like the best startup blogs:** "I" and "we", the owner's opinions in every section (a line from their own messages), real moments shown instead of summed up and an honest line on what didn't work. A joke only comes from a real detail.
- **Not the same move every section:** never a problem, then "So", then the fix, section after section.
- **Someone with no context gets it.** Explain every name, tool and term the first time: "Sam, our founder", "Figma, our design tool".
- **No timeline.** Days, dates and times only where they matter, never in the opening and never as headings.
- **Leave out the process and the edges:** who checked what, small fixes (a typo fixed, a colour swapped), the back-and-forth and people at the edge of the story. Say what we did, not what we fixed.
- **Short paragraphs where it's told, dot points where it's a list.** Every section opens with a line of its own. A list always has a one-line summary before it.
- **Plain, not AI.** No slogan at the start of a point, bold or not. No "X, not Y", "rather than" or "is what makes". No line that repeats the one before it.
- **Never reuse a line from a draft the user turned down,** even when it's in the chat.
- **Casual and direct,** with no em dashes and no sign-off.

## Cuts for other places
Only when the user asks and only from the finished write-up: the same facts, the same voice and nothing private.
- **LinkedIn:** under 200 words. The first line is the hook, then the take, the moment it got tested and the number. Short lines, ending on a real question.
- **Substack or a blog:** the write-up itself, with the reader's objection answered where it comes up.
- **Notion:** the write-up as it is.

## Checks
Run both with the whole reply between the EOF lines: the write-up and the notes under it. Nothing gets saved. `<skill folder>` is this skill's folder.

    python3 -I "<skill folder>/scripts/checks.py" --size project <<'EOF'
    <the reply>
    EOF
    python3 -I "<skill folder>/scripts/read_aloud.py" <<'EOF'
    <the reply>
    EOF

The size is quick, piece or project. `read_aloud.py` is the human check. A fresh reader with no context says back what we did and why it was cool, who it's for and whether it would pass as a post from a company known for writing well about its own work. Then it flags lines that sound like AI, lines they'd trip on, inside details and anything unclear. Each read takes about a minute and always finds something new, so it runs twice at most. If the reader gets it wrong, rewrite the opening. If a command can't run, check the same things by eye.

## Where it stops
Saving, Notion and anything other people see wait for the user's go.
