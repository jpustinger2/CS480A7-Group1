import csv
import re

# Some issues' message bodies are super long so thsi lets the csv reader handle very long fields
csv.field_size_limit(10**9)


def readRows(path):
    
    with open(path, mode="r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(line.replace("\0", "") for line in file))


CLEANING_RULES = [
    ("fenced code blocks", r"```.*?```", re.S),
    ("HTML comments (issue and PR templates)", r"<!--.*?-->", re.S),
    ("inline code", r"`[^`]*`", 0),
    ("links", r"https?://\S+", 0),
    ("HTML tags", r"<[^>]+>", 0),
    ("sign-off and issue-closing lines (Signed-off-by, Fixes #123, ...)",
     r"(?im)^\s*(signed-off-by|co-authored-by|fixes|closes|resolves|fix|close|resolve)\b.*$", 0),
    ("quoted replies (lines starting with >)", r"(?m)^>.*$", 0),
]
# Compiles the patterns just once so we dont have to rebuild them every time
COMPILED_RULES = [re.compile(pattern, flags) for _, pattern, flags in CLEANING_RULES]


def cleanText(text):
    text = (text or "").replace("\0", "")
    for rule in COMPILED_RULES:
        text = rule.sub(" ", text)
    return text


def splitSentences(text):
    return [s.strip() for s in re.split(r"[.!?\n]+", text) if len(s.strip()) >= 3]


def recordText(record, commentsByPr):
    parts = [record["title"], record["body"]]
    if record["record_type"] == "pr":
        comments = sorted(commentsByPr.get(record["number"].strip(), []), key=lambda c: c["created_at"])
        parts += [c["body"] for c in comments]
    return "\n".join(parts)


def recordSentences(record, commentsByPr):
    return splitSentences(cleanText(recordText(record, commentsByPr)))


def modelLabel(positive, negative):
    if positive and negative:
        return "mixed"
    elif positive:
        return "positive"
    elif negative:
        return "negative"
    return "neutral"
