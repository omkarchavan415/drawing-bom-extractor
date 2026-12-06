import argparse
import json
from pathlib import Path
from bom.pipeline import extract_pdf


def main():
    parser = argparse.ArgumentParser(description="Extract drawing parts lists as JSON")
    parser.add_argument("inputs", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    files = sorted(args.inputs.glob("*.pdf"))
    if not files:
        parser.error("Input folder must contain drawing PDFs")
    args.output.mkdir(parents=True, exist_ok=True)
    for path in files:
        result = extract_pdf(path)
        target = args.output / (path.stem+".json")
        target.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
        print(target, flush=True)


if __name__ == "__main__":
    main()
