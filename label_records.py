import argparse
import csv
from collections import defaultdict

from prepare_text import modelLabel, readRows

VALID_LABELS = {"positive", "negative", "neutral"}

def readLabels(path):
    
    labels = []

    with open(path, mode="r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()

            if line == "" or line.startswith("Row"):
                continue
            label = line.split(",")[-1]
            
            if label in VALID_LABELS:
                labels.append(label)
    return labels


def main():

    parser = argparse.ArgumentParser()
    parser.add_argument("--index", default="sentences_index.csv", help="says which record each sentence came from")
    parser.add_argument("--predictions", required=True, help="one label per sentence, in the same order")
    parser.add_argument("--analysis", default="analysis_dataset.csv", help="analysis dataset from Delivery 1")
    parser.add_argument("--output", default="analysis_dataset_sentistrength_se.csv")
    args = parser.parse_args()

    index = readRows(args.index)
    labels = readLabels(args.predictions)

    
    if len(labels) != len(index):
        raise SystemExit(f"{len(labels)} labels but {len(index)} sentences. They must match line for line.")

    # count each record's positive and negative sentences
    positiveCount = defaultdict(int)
    negativeCount = defaultdict(int)

    for indexRow, label in zip(index, labels):
        record = (indexRow["record_type"], indexRow["number"])

        if label == "positive":
            positiveCount[record] += 1
        elif label == "negative":
            negativeCount[record] += 1

   
    analysis = readRows(args.analysis)
    columns = list(analysis[0].keys()) + ["positive_sentences", "negative_sentences", "model_label"]
    record_Label_Counts = defaultdict(int)

    with open(args.output, mode="w", newline="", encoding="utf-8") as outputFile:
        writer = csv.DictWriter(outputFile, columns)
        writer.writeheader()

        for row in analysis:
            record = (row["record_type"], row["number"])
            positive = positiveCount[record]
            negative = negativeCount[record]

            row["positive_sentences"] = positive
            row["negative_sentences"] = negative
            row["model_label"] = modelLabel(positive > 0, negative > 0)
            
            record_Label_Counts[row["model_label"]] += 1
            writer.writerow(row)

    print(f"Wrote {args.output} ({len(analysis)} rows). Record labels: {dict(record_Label_Counts)}")


if __name__ == "__main__":
    main()