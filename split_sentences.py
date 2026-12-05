import argparse
import csv
from collections import defaultdict

from prepare_text import readRows, recordSentences

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default="filtered_data.csv", help="filtered issues + PRs")
    parser.add_argument("--comments", default="filtered_comments.csv", help="filtered PR comments")
    parser.add_argument("--analysis", default="analysis_dataset.csv", help="analysis dataset from Delivery 1")
    parser.add_argument("--output", default="sentences_input.csv", help="one sentence per line")
    parser.add_argument("--index", default="sentences_index.csv", help="maps each line to a record")
    args = parser.parse_args()

    # looks up each recore's text, and each PR's comments
    data = {(r["record_type"], r["number"]): r for r in readRows(args.data)}
    comments_By_Pr = defaultdict(list)

    for comment in readRows(args.comments):
        comments_By_Pr[comment["pr_number"].strip()].append(comment)

    linecount = 0

    with open(args.output, mode="w", newline="", encoding="utf-8") as sentenceFile, \
            open(args.index, mode="w", newline="", encoding="utf-8") as indexFile:

        sentenceWriter = csv.writer(sentenceFile)
        indexWriter = csv.writer(indexFile)
        indexWriter.writerow(["line", "record_type", "number"])

        # goes through the records in the analysiss dataset. make it one sentence per line
        for row in readRows(args.analysis):
            recordType = row["record_type"]
            number = row["number"]
            record = data[(recordType, number)]

            for sentence in recordSentences(record, comments_By_Pr):
                linecount += 1
                sentenceWriter.writerow([sentence])
                indexWriter.writerow([linecount, recordType, number])

    print(f"Wrote {linecount} sentences to {args.output} and the index to {args.index}")

if __name__ == "__main__":
    main()