"""The human check: a fresh reader with no context reads a work story the way a stranger would.

    python3 -I scripts/read_aloud.py < reply.md
    python3 -I scripts/read_aloud.py --model claude-opus-5-5 < reply.md     a different reader

It asks the reader to:
- say back, in two sentences, what we did and why it was cool, so you can see whether a reader gets it
- say who it thinks the story is written for, so you can see whether the reader comes through
- say whether it would pass as a post from a company known for writing well about its own work and, if not, what gives
  it away
- flag every line that would make a reader stop: ai (it sounds like AI wrote it), trip (you'd stumble on it out loud),
  inside (a detail only the team cares about) and unclear (an outsider wouldn't get it)

The reader is a clean Claude Code session on a different model from the writer, in an empty folder, with no tools, so it
only sees the story. Quoted messages are left alone: they're real, as sent. It exits 1 if it flags anything or says the
story wouldn't pass. Nothing gets saved.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile

MODEL = "claude-fable-5-2"  # pick a different model from the one writing the stories
CLAUDE_BIN = os.environ.get("CLAUDE_BIN") or os.environ.get("CLAUDE_CODE_EXECPATH") or "claude"
DROP = {"CLAUDE_CODE_EFFORT_LEVEL", "CLAUDE_EFFORT", "ANTHROPIC_MODEL", "ANTHROPIC_DEFAULT_OPUS_MODEL"}
KINDS = ("ai", "trip", "inside", "unclear")
# The posts a write-up should pass as.
LIKE = "a post from a company known for writing well about its own work"

PROMPT = """You're reading a write-up of a piece of work a team did. They'll use it for content later. It says what happened, why it mattered and what they learned. Their LinkedIn or Substack posts get cut from it. Read it the way someone outside the company would: a stranger on LinkedIn who has never heard of them. You didn't write it.

Do four things.
1. Say back, in two short sentences, what they did and why it was cool. If you can't tell, say that.
2. Say who you think it's written for, in a few words. If you can't tell, say that.
3. Say whether it would pass as {like}. Those read like one person with a point of view telling you what happened: their own opinions, real moments, jokes from real details, what went wrong and headings in sentence case that tell the story. If it wouldn't pass, name what gives it away.
4. Flag every line that would make you stop reading:
   - ai: it sounds like AI wrote it, not a person. A slogan headline with an explanation after it, a stock phrase like "rather than", "X, not Y", "is what makes" or "the key", a neat rule of three, filler or advice nobody asked for.
   - trip: a line you'd stumble on reading it out loud or a phrase that doesn't really mean anything.
   - inside: a detail only the team would care about, like who checked what or a small fix.
   - unclear: something an outsider wouldn't understand without more context.

Two parts are reference material for the writer, not story, so don't flag them: lines that start with > (real messages, quoted exactly as they were sent) and anything after the story's closing --- line, like the reader, the argument and where the files are. Don't flag style choices that read fine. Leave lines that work alone.

Reply with JSON only: {{"says_back": "<two sentences>", "reader": "<who it's for>", "post": {{"passes": <true or false>, "gives_away": ["<what gives it away, one short phrase each>"]}}, "flags": [{{"kind": "<ai, trip, inside or unclear>", "quote": "<the exact words, 15 at most>", "why": "<one short sentence>"}}]}}. Use an empty list for gives_away if it passes and for flags if it reads clean.

The story:
<story>
{story}
</story>"""


def read(story, model=MODEL):
    env = {k: v for k, v in os.environ.items() if k not in DROP}
    env["CLAUDE_CODE_DISABLE_AUTO_MEMORY"] = "1"
    with tempfile.TemporaryDirectory() as d:
        p = subprocess.run([CLAUDE_BIN, "-p", "--model", model, "--no-session-persistence", "--output-format", "json",
                            "--setting-sources", "project", "--strict-mcp-config", "--disable-slash-commands", "--tools", ""],
                           cwd=d, env=env, input=PROMPT.format(like=LIKE, story=story),
                           capture_output=True, text=True, timeout=600, check=False)
    try:
        result = json.loads(p.stdout).get("result", "")
    except ValueError:
        result = p.stdout or p.stderr
    m = re.search(r"\{.*\}", result or "", re.DOTALL)
    if not m:
        raise RuntimeError(f"no answer from the reader: {(result or p.stderr)[:200]}")
    out = json.loads(m.group(0))
    out["flags"] = [f for f in out.get("flags", []) if isinstance(f, dict) and f.get("kind") in KINDS]
    post = out.get("post") if isinstance(out.get("post"), dict) else {}
    out["post"] = {"passes": post.get("passes") is True, "gives_away": [str(g) for g in post.get("gives_away") or []]}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=MODEL, help="the reader's model, different from the one writing")
    a = ap.parse_args()
    out = read(sys.stdin.read(), a.model)
    print(f"Says back: {out.get('says_back', '').strip()}")
    print(f"Written for: {str(out.get('reader', '')).strip()}")
    print(f"Would pass: {'yes' if out['post']['passes'] else 'no'}")
    for g in out["post"]["gives_away"]:
        print(f"- gives it away: {g}")
    for f in out["flags"]:
        print(f"- {f['kind']}: \"{f.get('quote', '')}\" ({f.get('why', '')})")
    print("Reads clean" if not out["flags"] else f"{len(out['flags'])} flag(s)")
    sys.exit(1 if out["flags"] or not out["post"]["passes"] else 0)


if __name__ == "__main__":
    main()
