import argparse
import re
from collections import Counter


def sentence_Label(positive, negative):
    negativesStrength = abs(negative)    

    if positive > negativesStrength:
        return "positive"

    elif negativesStrength > positive:
        return "negative"
    else:
        return "neutral"


def main():

    parser = argparse.ArgumentParser()
    parser.add_argument("--scores", required=True, help="output file from SentiStrength-SE (line number, positive score, negative score)")
    parser.add_argument("--output", default="sentence_labels.csv", help="one label per sentence, in the same order")
    args = parser.parse_args()

    labelCounts = Counter()
    sentenceCount = 0

    with open(args.scores, mode="r", encoding="utf-8") as scoresFile, \
            open(args.output, mode="w", encoding="utf-8") as outputFile:
        outputFile.write("Row,Predicted\n")

        for line in scoresFile:
            if not line.strip():
                continue

            match = re.match(r"^\s*(\d+)\s+(\d+)\s+(-\d+)\s*$", line)
            if not match:
                raise SystemExit(f"Could not read this line: {line!r}")

            line_number = int(match.group(1))
            positive = int(match.group(2))
            negative = int(match.group(3))

            # couts up
            sentenceCount += 1
            if line_number != sentenceCount:
                raise SystemExit(f"Line numbers are out of order at {line_number}, expected {sentenceCount}")

            label = sentenceLabel(positive, negative)
            labelCounts[label] += 1
            outputFile.write(f"{sentenceCount},{label}\n")

    print(f"Wrote {args.output}: {sentenceCount} sentences. {dict(labelCounts)}")


if __name__ == "__main__":
    main()