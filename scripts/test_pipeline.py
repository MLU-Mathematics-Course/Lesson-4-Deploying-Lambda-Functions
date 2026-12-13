import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lambda_function import (
    extract_transcript,
    analyze_conversation
)


def main():
    transcript_path = ROOT / "tests" / "demo-transcript.json"

    with transcript_path.open() as f:
        data = json.load(f)

    print("\n=== TRANSCRIPT EXTRACTION ===\n")

    transcript = extract_transcript(data)
    print(transcript)

    expected = (
        "spk_0: I would like to reserve a hotel room.\n"
        "spk_1: The rate is $150 per night.\n"
        "spk_0: That sounds great.\n"
        "spk_1: Your reservation is confirmed."
    )

    assert transcript == expected, "Transcript extraction failed"

    print("\nTranscript extraction test passed.")

    print("\n=== BEDROCK CONVERSATION ANALYSIS ===\n")

    analysis = analyze_conversation(transcript)

    print(json.dumps(analysis, indent=2))

    print("\n=== PIPELINE TEST PASSED ===")


if __name__ == "__main__":
    main()
