# 📖 Work Story

**An agent skill that turns a long chat with your AI into a write-up you can use for content.**

Like everyone, I do most of my work in chats with AI now. The annoying thing about being so AI reliant is that you are doing a million cool things at once across different chats. Stuff that you wish you could share or write about.

So I made a skill that finds the story in a chat and writes it up as a doc you or your team can read or a post you'd put out.

## What to use it for

Any chat where you tested, built or shipped something. It picks a template for the kind of work:

- **A hunch you tested,** like whether a new channel is really bringing in leads. It lays out the hunch, how you checked and the honest answer.
- **A build that went through versions,** like an outbound sequence you rewrote after every round of replies. Each version gets a section, so people see how you got there.
- **Decisions you made,** like which events to sponsor this year. Each one comes with why and who it's not for.
- **Something you shipped or announced,** like a product launch or a rebrand. It leads with the news, then the proof, bad news included.
- **A memo with numbers,** like the case for next quarter's budget. The numbers come with the objection you expect.

## How it finds the story

Before it writes a word, it works out two things from your chat:

- **Who it's for:** the person who'd care, someone with the problem you solved. It takes this from your first message, since that's where the problem is.
- **Your point:** your own strongest take, in your words.

The write-up gets built around those two. It shows you both with the line each came from, so you can check it. Facts, numbers and quotes only come from your chat and the files you point it at.

Then two checks run. A script catches the basics, like headings that are just dates. A fresh AI reads the draft cold, tells you what it thinks you did and flags lines that sound like AI. Those get fixed before you see it.

## What comes out

| Part | What's in it |
|---|---|
| **Title and headings** | The whole story at a glance |
| **Opening** | Your take, what was at stake and a number |
| **The story** | Short sections in the template's order |
| **What went out** | Any emails or posts you sent, word for word |
| **How it's going** | The honest result, even "we don't know yet" |
| **What we learned** | What you'd tell someone doing the same thing |

## How to use it

Finish the work in a chat, then type `/work-story` or ask it to write the chat up. Two ways I use it:

- **Internal docs.** I researched whether AI search was becoming a real channel for us. It turned the chat into an internal doc for our Notion, ready to paste.
- **Content.** I ran a GTA VI campaign that went viral. It wrote up how the design changed, version by version.

For LinkedIn, ask it to turn the write-up into a post.

## Install

It's an agent skill: a `SKILL.md` your AI reads and follows.

- **Claude app:** download `work-story.zip` from the latest release and upload it in your skills settings.
- **Claude Code:** clone it into your skills folder.

  ```bash
  git clone https://github.com/stefanmanojlovic2/work-story.git ~/.claude/skills/work-story
  ```

- **Codex, Cursor or Copilot:** put the `work-story` folder in your agent's skills folder.

The script check needs Python, which the Claude app already has. The fresh read needs Claude Code, so anywhere else your AI does that read itself.

## What's in the repo

```
SKILL.md      the templates and the rules it writes by
references/   real openings it learns from
scripts/      the script check and the fresh read
```

## License

MIT. See [LICENSE](LICENSE).

Built by [Stefan Manojlovic](https://www.linkedin.com/in/stefanmanojlovic2/?skipRedirect=true), Marketing at [Snitcher](https://www.snitcher.com/?utm_medium=social&utm_source=github&utm_content=work-story)
