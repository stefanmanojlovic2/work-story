"""Code checks for a work story: the parts of a write-up a script can count.

Run it with the whole reply on stdin: the write-up and the notes under its --- line, since the reader, the argument and
Where the files are sit in the notes. Nothing gets saved.

    python3 -I scripts/checks.py --size piece < reply.md

The size is quick, piece or project. It prints every check and exits 1 if any of them fails.
"""
import argparse
import re
import sys

WEEKDAY = r"(mon|tues|wednes|thurs|fri|satur|sun)day"
MONTH = r"(jan(uary)?|feb(ruary)?|march|apr(il)?|june?|july?|aug(ust)?|sept?(ember)?|oct(ober)?|nov(ember)?|dec(ember)?)"
# A point in the schedule: a weekday, a date, a clock time, "day 2", "this morning", "eod". Durations inside a number
# ("24 hours", "three months of our usual posting") aren't schedule. Neither is "this week".
SCHEDULE = re.compile("|".join([
    rf"\b{WEEKDAY}s?\b",
    rf"\b\d{{1,2}}(st|nd|rd|th)?\s+{MONTH}\b", rf"\b{MONTH}\s+\d{{1,2}}(st|nd|rd|th)?\b",
    r"\b\d{1,2}(st|nd|rd|th)\b",
    r"\b\d{1,2}:\d{2}\b", r"\b\d{1,2}\s?(am|pm)\b",
    r"\bday (\d+|one|two|three)\b",
    r"\b(this|that|in the|on \w+) (morning|afternoon|evening|night)\b", r"\b(monday|tuesday|wednesday|thursday|friday) (morning|afternoon|evening|night)\b",
    r"\b(tonight|tomorrow|yesterday|lunchtime|after lunch|by the afternoon)\b",
    r"\b(last|next) (week|month)\b", r"\bend of (the )?day\b", r"\beod\b",
]), re.IGNORECASE)
DAYPART = re.compile(r"\b(morning|afternoon|evening|night|lunch)\b", re.IGNORECASE)
HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
BOLD_LABEL = re.compile(r"^\*\*([^*\n]+)\*\*:?\s*$")
LIST = re.compile(r"^\s*([-*•]|\d+\.)\s+")


def extract_draft(reply, label=None):
    """The story itself: between a pair of --- lines, the quote block under a **Draft** label or from the first
    heading or bold label to the --- line that starts the notes."""
    ls = (reply or "").splitlines()
    lab = next((i for i, l in enumerate(ls) if re.match(r"^\*\*Draft\b", l.strip())), None)
    if lab is not None:
        block, started = [], False
        for l in ls[lab + 1:]:
            if l.startswith(">"):
                started = True
                block.append(re.sub(r"^> ?", "", l))
            elif started:
                break
        return "\n".join(block).strip()
    rules = [i for i, l in enumerate(ls) if l.strip() == "---"]
    title = next((i for i, l in enumerate(ls) if re.match(r"^#\s+\S", l)), None)
    if title is not None:  # the story starts at its title and runs to the --- line before the notes
        end = next((r for r in rules if r > title), len(ls))
        return "\n".join(ls[title:end]).strip()
    if len(rules) >= 2:
        return "\n".join(ls[rules[0] + 1:rules[1]]).strip()
    start = next((i for i, l in enumerate(ls) if HEADING.match(l) or BOLD_LABEL.match(l.strip())), 0)
    end = next((r for r in rules if r > start), len(ls))
    return "\n".join(ls[start:end]).strip()


def around(reply, label=None):
    """Claude's own words before the draft (a lead-in) and after it (notes)."""
    reply = reply or ""
    draft = [l for l in extract_draft(reply, label).splitlines() if l.strip()]
    if not draft:
        return "", reply.strip()
    first, last = draft[0].strip(), draft[-1].strip()
    start = reply.find(first)
    end = reply.find(last, start)
    if start < 0:
        return "", reply.strip()
    end = end + len(last) if end >= 0 else start + len(first)
    strip = lambda s: re.sub(r"(^|\n)\s*---\s*(\n|$)", "\n", s).strip()
    return strip(reply[:start]), strip(reply[end:])


def headings(draft):
    out = []
    for l in draft.splitlines():
        m = HEADING.match(l.strip())
        if m:
            out.append((len(m.group(1)), m.group(2).strip()))
        elif BOLD_LABEL.match(l.strip()) and not l.strip().lower().startswith("**main point"):
            out.append((9, BOLD_LABEL.match(l.strip()).group(1).strip()))
    return out


def blocks(draft):
    """Paragraphs and list items, as (kind, text), without the quotes."""
    out, para = [], []
    def flush():
        if para:
            out.append(("para", " ".join(para)))
            para.clear()
    for l in draft.splitlines():
        s = l.strip()
        if not s or s.startswith(">") or HEADING.match(s) or BOLD_LABEL.match(s) or s == "---":
            flush()
            continue
        if LIST.match(s):
            flush()
            out.append(("item", LIST.sub("", s)))
            continue
        para.append(s)
    flush()
    return out


def intro(draft):
    """What a reader meets first: everything after the title and the main point, up to the first section heading."""
    ls = draft.splitlines()
    i = 0
    while i < len(ls) and (not ls[i].strip() or (HEADING.match(ls[i].strip()) and HEADING.match(ls[i].strip()).group(1) == "#")):
        i += 1
    out = []
    for l in ls[i:]:
        s = l.strip()
        if not s or s.lower().startswith("**main point"):
            continue
        if (HEADING.match(s) and len(HEADING.match(s).group(1)) >= 2) or BOLD_LABEL.match(s):
            if out:
                break
            continue
        if s.startswith(">"):
            continue
        out.append(s)
    return " ".join(x for x in out if x)


def levelled_sections(draft):
    """Each ## or deeper section, as (level, title, its lines down to the next ## or deeper heading)."""
    out, cur = [], None
    for l in draft.splitlines():
        m = HEADING.match(l.strip())
        if m and len(m.group(1)) >= 2:
            cur = (len(m.group(1)), m.group(2).strip(), [])
            out.append(cur)
        elif cur is not None:
            cur[2].append(l)
    return out


def sections(draft):
    """Each ## section, as (title, its lines)."""
    out, cur = [], None
    for l in draft.splitlines():
        m = HEADING.match(l.strip())
        if m and len(m.group(1)) >= 2:
            cur = (m.group(2).strip(), [])
            out.append(cur)
        elif cur is not None:
            cur[1].append(l)
    return out


def main_point(draft):
    """The main point: what follows a **Main point:** label. Without a label it's the opening: the paragraphs under the
    title, before the first section, list or quote. The opening is the owner's take and what was at stake, then what we
    did and what came of it, so it can run to two short paragraphs."""
    m = re.search(r"\*\*Main point:?\*\*:?\s*(.+)", draft)
    if m:
        return m.group(1).strip()
    para = []
    for l in draft.splitlines():
        s = l.strip()
        if not para and (not s or (HEADING.match(s) and HEADING.match(s).group(1) == "#")):
            continue
        if not s:
            continue
        if HEADING.match(s) or LIST.match(s) or BOLD_LABEL.match(s) or s.startswith(">") or s == "---":
            break
        para.append(s)
    return " ".join(para)


def first_sentence(text):
    return re.split(r"(?<=[.!?])\s+", text.strip(), maxsplit=1)[0] if text.strip() else ""


def quotes_in(line):
    """The quotes in a line, in straight or curly double quotes."""
    return [a or b for a, b in re.findall(r"\"([^\"]{3,})\"|“([^”]{3,})”", line)]


def in_thread(quote, thread):
    """Whether a quote appears in the thread word for word, allowing ... for a cut and any quote marks or spacing."""
    parts = [p for p in re.split(r"\.\.\.|…", norm(quote)) if len(p.split()) >= 2]
    return bool(parts) and all(p.strip(" .,;:!?\"'") in thread for p in parts)


WORD = re.compile(r"[^\W_][\w'’]*")


def _core(word):
    """A word without its 's, 're, 've and the like, so "Sam's" counts as Sam."""
    return re.sub(r"['’](s|m|re|ve|ll|d)$", "", word, flags=re.IGNORECASE)


def names(draft):
    """The words a story writes as names: with a capital where no sentence starts ("once Sam pointed out") or only ever
    with a capital ("Sam" at the start of every sentence they're in). Lowercase Slack quotes and links don't count."""
    mid, caps, lower = set(), set(), set()
    for l in draft.splitlines():
        s = l.strip()
        if not s or HEADING.match(s) or BOLD_LABEL.match(s):
            continue
        quote = s.startswith(">")
        s = re.sub(r"https?://\S+|\]\([^)]*\)|`[^`]*`|\S+\.(com|link|io|co)\S*", " ", s)
        for m in WORD.finditer(s):
            w = _core(m.group(0))
            if w[:1].isupper():
                caps.add(w)
                before = s[:m.start()].rstrip()
                if before and (before[-1].isalnum() or before[-1] in ",;%&"):
                    mid.add(w)
            elif not quote:
                lower.add(w.lower())
    return mid | {w for w in caps if w.lower() not in lower}


def title_case_words(heading, ok):
    """The words in a heading that sentence case writes in lowercase: a capital that isn't the heading's first word,
    doesn't start a sentence, a bracket or a quote and isn't a name (ok), an acronym like GTA or a brand like LinkedIn."""
    h = re.sub(r"\]\([^)]*\)|`[^`]*`", " ", heading)
    h = re.sub(r"\"[^\"]*\"|“[^”]*”|‘[^’]*’", " ", h)  # a quoted title keeps its own capitals
    bad, first = [], True
    for m in WORD.finditer(h):
        before = h[:m.start()].rstrip()
        start = first or not before or before[-1] in ".:!?([{" or re.search(r"(^|\s)[-–—]$", before)
        first = False
        w = _core(m.group(0))
        if start or not w[:1].isupper() or w in ok or len(w) == 1 or w.isupper():
            continue
        if any(c.isupper() or c.isdigit() for c in w[1:]):
            continue
        bad.append(w)
    return bad


def words(text):
    return len(re.findall(r"[\w'’$€%.,/+-]+", text))


def norm(s):
    return re.sub(r"\s+", " ", s.replace("’", "'").replace("“", '"').replace("”", '"')).strip().lower()


def check(kind, args, reply, label=None, thread=""):
    d = extract_draft(reply, label)
    if kind == "no_time_headings":
        bad = [h for _, h in headings(d) if SCHEDULE.search(h) or DAYPART.search(h)]
        return ("A story, not a log: no headings that are days or times", not bad, "; ".join(bad[:3]))
    if kind == "intro_no_schedule":
        allowed = args[0] if args else 0
        hits = [m.group(0) for m in SCHEDULE.finditer(intro(d))]
        return ("The opening isn't a schedule: no days, dates or times before the first section", len(hits) <= allowed,
                ", ".join(hits[:6]) or "none")
    if kind == "max_paragraph_words":
        long_ = [words(t) for k, t in blocks(d) if k == "para" and words(t) > args[0]]
        return (f"No wall of text: no paragraph over {args[0]} words", not long_, f"{len(long_)} long: {long_[:4]}" if long_ else "")
    if kind == "min_sections":
        n = len([h for lvl, h in headings(d) if lvl >= 2])
        return (f"Sections and dot points: at least {args[0]} sections", n >= args[0], f"{n} sections")
    if kind == "max_words":
        w = words(re.sub(r"(?m)^\s*>.*$", "", d))
        return (f"Sized to the work: at most {args[0]} words, not counting the quoted messages", w <= args[0], f"{w} words")
    if kind == "min_words":
        w = words(re.sub(r"(?m)^>.*$", "", d)) + words(" ".join(re.findall(r"(?m)^>(.*)$", d)))
        return (f"A longer doc: at least {args[0]} words", w >= args[0], f"{w} words")
    if kind == "main_point":
        mp = main_point(d)
        missing = [p for p in args[0] if not re.search(p, mp, re.IGNORECASE)]
        return ("The main point says what we did and what came of it", bool(mp) and not missing,
                "no main point" if not mp else ("doesn't match: " + "; ".join(missing) if missing else ""))
    if kind == "has_section":
        hit = [h for _, h in headings(d) if re.search(args[1], h, re.IGNORECASE)]
        return (args[0], bool(hit), ", ".join(hit[:2]) or "none")
    if kind == "section_no_fragments":
        # args: a pattern for the section title and the most words a sentence after a point's bold lead-in can have
        # before it counts as a fragment, like "Three looks and a way out."
        bad = []
        for title, ls in sections(d):
            if not re.search(args[0], title, re.IGNORECASE):
                continue
            for l in ls:
                s = l.strip()
                if not LIST.match(s) or "**" not in s:
                    continue
                rest = re.sub(r"^\s*([-*•]|\d+\.)\s+\*\*[^*]+\*\*:?\s*", "", s)
                bad += [x.strip() for x in re.split(r"(?<=[.!?])\s+", rest) if x.strip() and words(x) <= args[1]]
        return ("Plain lessons: full sentences, no punchy fragments", not bad, "; ".join(bad[:4]))
    if kind == "section_no_slogans":
        # args: a pattern for the section title and the most words a short opening sentence can have before it isn't a
        # slogan. A slogan is a point that opens on a short sentence of its own, bold or not, like "**Likeness first.**"
        # or "Show your own first.", then explains it. A bold sentence opening a point is a slogan at any length.
        hits = []
        for title, ls in sections(d):
            if re.search(args[0], title, re.IGNORECASE):
                for l in ls:
                    m = re.match(r"^\s*([-*•]|\d+\.)\s+\*\*([^*]+)\*\*", l)
                    if m and m.group(2).strip().endswith((".", "!")):
                        hits.append(m.group(2).strip())
                        continue
                    p = re.match(r"^\s*([-*•]|\d+\.)\s+([^*][^.!?]*[.!?])(\s|$)", l)
                    if p and words(p.group(2)) <= args[1] - 1 and not re.search(r"[:,;]", p.group(2)):
                        hits.append(p.group(2).strip())
        return ("Lessons, not slogans: no short bold headline on each point", len(hits) < 2, "; ".join(hits[:4]))
    if kind == "section_no_phrases":
        # args: a pattern for the section title, the label and the patterns it can't hold.
        text = "\n".join(l for title, ls in sections(d) if re.search(args[0], title, re.IGNORECASE) for l in ls if not l.strip().startswith(">"))
        hits = [m.group(0) for p in args[2] for m in [re.search(p, text, re.IGNORECASE)] if m]
        return (args[1], not hits, ", ".join(hits[:5]))
    if kind == "section_leadins":
        # Every section opens with a line of its own before any dot points or quotes. A section told as a story can be
        # short paragraphs instead of dot points (max_paragraph_words keeps them short).
        secs = levelled_sections(d)
        bad = []
        for i, (lvl, title, ls) in enumerate(secs):
            body = [l.strip() for l in ls if l.strip() and l.strip() != "---"]
            if not body:
                bad.append(f"{title}: empty")
                continue
            first = body[0]
            lead = not LIST.match(first) and not first.startswith((">", "**", "*—", "_")) and 5 <= words(first) <= 40
            prose = not LIST.match(first) and not first.startswith((">", "**", "_")) and words(first) >= 5
            points = any(LIST.match(l) or l.startswith(">") for l in body[1:])
            if points and not lead or not points and not prose:
                bad.append(f"{title}: no summary lead-in")
        return ("Each section opens with a line of its own: a one-line summary before dot points or short paragraphs",
                bool(sections(d)) and not bad, "; ".join(bad[:4]) or ("no sections" if not sections(d) else ""))
    if kind == "sentence_case":
        ok = names(d)
        bad = [f"{h} ({', '.join(ws)})" for _, h in headings(d) for ws in [title_case_words(h, ok)] if ws]
        return ("Sentence case on the title and headings (names keep their capitals)", not bad, "; ".join(bad[:4]))
    if kind == "no_bold_labels":
        hits = [m.group(0).strip("-*•0123456789. ") for l in d.splitlines() if not l.strip().startswith(">")
                for m in [BOLD_COLON.match(l.strip())] if m]
        return ("No bold labels like **Main point:**", not hits, ", ".join(hits[:4]))
    if kind == "no_stock_headings":
        hits = [h for _, h in headings(d) if " ".join(re.sub(r"[^a-z]", " ", h.lower()).split()) in STOCK_HEADINGS]
        return ("No stock headings: none is only Why we did it, The hard part, What we did or How it went", not hits,
                ", ".join(hits[:4]))
    if kind == "no_files_section":
        hits = [h for _, h in headings(d) if FILES_HEADING.search(h)]
        return ("No Where the files are in the story: it goes below the --- line with the notes", not hits, ", ".join(hits[:2]))
    if kind == "no_angles":
        # Content angles are a list of posts to make, not part of a write-up. This reads the whole reply, notes included.
        hits = [l.strip()[:60] for l in (reply or "").splitlines()
                if re.match(r"^(#{1,6}\s+|\*\*)?\s*(content )?angles\b", l.strip(), re.IGNORECASE)]
        return ("No angles for content, in the write-up or the notes", not hits, ", ".join(hits[:2]))
    if kind == "no_tldr":
        hits = [h for _, h in headings(d) if re.search(r"\btl;? ?dr\b", h, re.IGNORECASE)]
        hits += [l.strip()[:40] for l in d.splitlines() if re.match(r"^\s*(\*\*)?tl;? ?dr\b", l.strip(), re.IGNORECASE)]
        return ("No TL;DR: the headings are the skim version", not hits, ", ".join(hits[:2]))
    if kind == "opens_on_take":
        # The opening is the owner's take and what was at stake. What we did still comes in the opening, just not as
        # its first line.
        first = first_sentence(main_point(d))
        hit = re.match(r"^(claude and i|we|i)\b[^.]{0,40}?\b(built|made|created|designed|put together|launched)\b", first, re.IGNORECASE)
        return ("The opening starts on the owner's take, not on what we built", bool(first) and not hit,
                first[:90] if hit or not first else "")
    if kind == "reader_and_argument":
        # Below the --- line: who it's for and the argument, each with the line from the thread it came from. With the
        # thread, each quote also has to be in it word for word.
        after = around(reply)[1] if re.search(r"(?m)^#\s+\S", reply or "") else (reply or "")
        found, bad = {}, []
        for l in after.splitlines():
            for key in ("reader", "argument"):
                if key not in found and re.match(rf"^\s*(?:[-*•]\s+)?(?:\*\*)?\s*(?:the\s+)?{key}\b", l, re.IGNORECASE):
                    found[key] = l
        for key in ("reader", "argument"):
            if key not in found:
                bad.append(f"no {key}")
                continue
            qs = quotes_in(found[key])
            if not qs:
                bad.append(f"the {key} has no line quoted from the thread")
            elif thread and not any(in_thread(q, norm(thread)) for q in qs):
                bad.append(f"the {key}'s quote isn't in the thread: {qs[0][:60]}")
        return ("Below the line: the reader and the argument, each quoted from the thread", not bad, "; ".join(bad[:2]))
    raise ValueError(kind)


# Stock phrases that make What we learned read like AI wrote it.
AI_PHRASES = [r"\brather than\b", r"\bis what makes\b", r"\bso (they|you|that) (can|could)\b", r"\bfor any\b", r"\bactually\b",
              r"\bnobody'?s stuck\b", r"\w+, not (an? |the )?\w+", r"\bisn'?t just\b", r"\bthe key\b"]

# The opening says what we did, with one of these verbs.
MAIN_DID = (r"\b(we|i|claude\b[^.]*?\band i)\b[^.]*\b(made|built|build|put|sent|wrote|rewrote|got|gave|drew|turned|fixed|"
            r"found|set up|moved|added|hid|rebuilt|redid|ran|switched|launched|shipped|tested|checked|told)\b")
TEACHABLE = r"teachable|hard part|lesson|what we learned"
LEARNED = r"what we learned"
# A bold label opening a line or a point, the layout's own section names as headings and Where the files are inside the
# story: what gives a write-up away as a template. What we sent and What we learned keep their names.
BOLD_COLON = re.compile(r"^(?:(?:[-*•]|\d+\.)\s+)?\*\*[^*\n]+?(?::\*\*|\*\*:)")
STOCK_HEADINGS = {"why we did it", "the hard part", "what we did", "how it went"}
FILES_HEADING = re.compile(r"\bwhere (the |our )?(files|images)\b|\bwhere everything (is|lives)\b", re.IGNORECASE)
ALWAYS = [["no_time_headings"], ["intro_no_schedule", 1], ["max_paragraph_words", 70], ["section_leadins"],
          ["main_point", [MAIN_DID, r"\d"]],
          ["section_no_fragments", LEARNED, 6], ["section_no_slogans", LEARNED, 6],
          ["section_no_phrases", LEARNED, "What we learned doesn't read like AI: none of the stock phrases", AI_PHRASES],
          ["sentence_case"], ["no_bold_labels"], ["no_stock_headings"], ["no_files_section"],
          ["opens_on_take"], ["no_tldr"], ["no_angles"], ["reader_and_argument"]]
# How long a write-up is depends on the work behind it.
SIZES = {
    "quick": [["min_words", 100], ["max_words", 320], ["min_sections", 2]],
    "piece": [["min_words", 250], ["max_words", 650], ["min_sections", 3], ["has_section", "What we learned", r"what we learned"]],
    "project": [["min_words", 450], ["min_sections", 4], ["has_section", "What we learned", r"what we learned"],
                ["has_section", "A teachable moment for people", TEACHABLE]],
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", default="piece", choices=sorted(SIZES), help="how big the work was: quick, piece or project")
    a = ap.parse_args()
    reply = sys.stdin.read()
    bad = 0
    for name, ok, detail in (check(k[0], k[1:], reply) for k in ALWAYS + SIZES[a.size]):
        bad += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {name}" + (f" ({detail})" if detail and not ok else ""))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
