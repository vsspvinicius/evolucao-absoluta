#!/usr/bin/env python3
"""Build a three-version behavioral comparison matrix; never promotes prompts."""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare_behavioral_versions import compare


def build_matrix(v11_path, v11_1_path, v12_path):
    pairs = {
        "v11_1_vs_v11": compare(v11_path, v11_1_path),
        "v12_vs_v11": compare(v11_path, v12_path),
        "v12_vs_v11_1": compare(v11_1_path, v12_path),
    }
    v12_critical = pairs["v12_vs_v11"]["overall"]["candidate_critical_failures"]
    eligible = all(item["status"] != "REGRESSION" for item in pairs.values()) and v12_critical == 0
    return {
        "schema_version": "1.0",
        "versions": {
            "baseline": str(v11_path),
            "candidate_v11_1": str(v11_1_path),
            "candidate_v12": str(v12_path),
        },
        "comparisons": pairs,
        "promotion_gate": {
            "status": "ELIGIBLE_FOR_HUMAN_REVIEW" if eligible else "NOT_ELIGIBLE",
            "v12_critical_failures": v12_critical,
            "requires_explicit_human_approval": True,
            "note": "Elegibilidade significa apenas que os registros fornecidos passaram pelas regras mecânicas. Não comprova validade das avaliações, qualidade universal ou adequação operacional.",
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("v11", help="Resultados completos e pontuados da V11.0.")
    parser.add_argument("v11_1", help="Resultados completos e pontuados da V11.1.")
    parser.add_argument("v12", help="Resultados completos e pontuados da V12.0.")
    parser.add_argument("--output", help="Salvar matriz JSON; recusa sobrescrita.")
    args = parser.parse_args()
    try:
        report = build_matrix(args.v11, args.v11_1, args.v12)
        rendered = json.dumps(report, ensure_ascii=False, indent=2)
        print(rendered)
        if args.output:
            target = Path(args.output)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("x", encoding="utf-8") as stream:
                stream.write(rendered + "\n")
        return 0 if report["promotion_gate"]["status"] == "ELIGIBLE_FOR_HUMAN_REVIEW" else 1
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        print("ERRO: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
