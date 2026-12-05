import argparse
import csv
import random
from collections import defaultdict

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font
from openpyxl.worksheet.datavalidation import DataValidation

from prepare_text import readRows

CLASSES = ["positive", "negative", "mixed", "neutral"]
MAX_TEXT = 3000


def keywordClass(row):
    positive = int(row["positive_buzzwords"]) > 0
    negative = int(row["negative_buzzwords"]) > 0

    if positive and negative:
        return "both"
    elif positive:
        return "pos_only"
    elif negative:
        return "neg_only"
    return "none"

def clip(text):
    text = (text or "").replace("\0", "").strip()
    if len(text) > MAX_TEXT:
        return text[:MAX_TEXT] + " ... [truncated, open the link to read the rest]"
    return text


def build_Comment_Text(comments):
    comments = sorted(comments, key=lambda c: c["created_at"])
    return clip("\n---\n".join(c["body"].strip() for c in comments))


def drawSample(analysis, perClass, extraCount, random_generator):
    byClass = defaultdict(list)
    for row in analysis:
        byClass[row["model_label"]].append(row)

    # 30 random records from each class 
    validation_sample = []
    for name in CLASSES:
        pool = sorted(byClass[name], key=lambda r: (r["record_type"], int(r["number"])))
        validation_sample.extend(random_generator.sample(pool, perClass))
    alreadyChosen = {(r["record_type"], r["number"]) for r in validation_sample}

   
    leftover = [r for name in ["negative", "mixed"] for r in byClass[name]
                if (r["record_type"], r["number"]) not in alreadyChosen]
    leftover.sort(key=lambda r: (r["record_type"], int(r["number"])))
    issues = [r for r in leftover if r["record_type"] == "issue"]
    prs = [r for r in leftover if r["record_type"] == "pr"]

    
    issuecount = round(extraCount * len(issues) / (len(issues) + len(prs)))
    extra = random_generator.sample(issues, issuecount) + random_generator.sample(prs, extraCount - issuecount)

    classSizes = {name: len(byClass[name]) for name in CLASSES}
    return validation_sample, extra, classSizes


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default="filtered_data.csv", help="filtered issues + PRs")
    parser.add_argument("--comments", default="filtered_comments.csv", help="filtered PR comments")
    parser.add_argument("--analysis", default="analysis_dataset_sentistrength_se.csv", help="analysis dataset with SentiStrength-SE labels")
    parser.add_argument("--per-class", type=int, default=30, help="validation records per class")
    parser.add_argument("--extra-coding", type=int, default=60, help="extra negative/mixed records")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--outdir", default=".")
    args = parser.parse_args()

    random_generator = random.Random(args.seed)
    analysis = readRows(args.analysis)

    validation_sample, extra, classSizes = drawSample(analysis, args.per_class, args.extra_coding, random_generator)
    print(f"Class sizes in the {len(analysis)} records: {classSizes}")
    print(f"Validation sample: {len(validation_sample)} ({args.per_class} per class). Extra sample: {len(extra)}")

    data = {(r["record_type"], r["number"]): r for r in readRows(args.data)}
    commentsByPr = defaultdict(list)

    for comment in readRows(args.comments):
        commentsByPr[comment["pr_number"].strip()].append(comment)

    members = [(r, True, False) for r in validation_sample] + [(r, False, True) for r in extra]

    # shuffle so the sample ids
    order = list(range(len(members)))
    random_generator.shuffle(order)

    keyFile = f"{args.outdir}/sample_key.csv"
    keyColumns = ["sample_id", "record_type", "number", "keyword_class", "positive_buzzwords", "negative_buzzwords", "model_label", "in_validation_sample", "in_extra_coding_sample"]

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "labels"
    sheet.append(["sample_id", "record_type", "title", "body", "pr_comments", "link",
                  "sentiment", "cause_code", "notes"])
    for cell in sheet[1]:
        cell.font = Font(bold=True)

    with open(keyFile, mode="w", newline="", encoding="utf-8") as keyOut:
        key_writer = csv.DictWriter(keyOut, keyColumns)
        key_writer.writeheader()

        for position, index in enumerate(order, start=1):
            row, inValidation, inExtra = members[index]
            sampleId = f"S{position:03d}"
            record = data[(row["record_type"], row["number"])]
            commentText = ""

            if row["record_type"] == "pr":
                commentText = build_Comment_Text(commentsByPr.get(row["number"].strip(), []))
            sheet.append([sampleId, row["record_type"], clip(record["title"]), clip(record["body"]),
                          commentText, record["html_url"], "", "", ""])
            key_writer.writerow({
                "sample_id": sampleId,
                "record_type": row["record_type"],
                "number": row["number"],

                "keyword_class": keywordClass(row),
                "positive_buzzwords": row["positive_buzzwords"],
                "negative_buzzwords": row["negative_buzzwords"],
                "model_label": row["model_label"],
                "in_validation_sample": int(inValidation),
                "in_extra_coding_sample": int(inExtra)})

    lastRow = sheet.max_row
    
    dropdown = DataValidation(type="list", formula1='"positive,negative,both,neither"', allow_blank=True)
    sheet.add_data_validation(dropdown)
    dropdown.add(f"G2:G{lastRow}")
    for column, width in zip("ABCDEFGHI", [10, 12, 40, 70, 70, 28, 14, 24, 30]):
        sheet.column_dimensions[column].width = width
    for row in sheet.iter_rows(min_row=2, max_row=lastRow):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    sheet.freeze_panes = "C2"

    guide = workbook.create_sheet("instructions")
    for line in [
        "Read each record's title, body and PR comments. Label it on your own. Do not discuss individual records with the other labeler.",
        "sentiment: what do the people writing express about the DOCUMENTATION?",
        "  positive = praise or satisfaction with documentation",
        "  negative = complaint or dissatisfaction with documentation",
        "  both = clearly contains both",
        "  neither = neutral, or not about documentation (for example a build or code issue)",
        "cause_code: only if sentiment is negative or both. Write a short phrase for WHY (for example: outdated, missing, unclear, hard to find). Use your own words. We merge them into a codebook later.",
        "notes: optional. Write anything uncertain.",
        "Some text is cut after 3,000 characters. Use the link if you need the rest.",
    ]:
        guide.append([line])
    guide.column_dimensions["A"].width = 140
    workbook.save(f"{args.outdir}/labeling_sheet.xlsx")
    print(f"Wrote {args.outdir}/labeling_sheet.xlsx ({len(members)} rows, blind) and {keyFile}")


if __name__ == "__main__":
    main()