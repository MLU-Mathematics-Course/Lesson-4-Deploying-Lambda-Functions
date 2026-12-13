import json
import logging
import os

from pathlib import Path
from urllib.parse import unquote_plus

import boto3
from jinja2 import Environment, FileSystemLoader, StrictUndefined


# Logging configuration
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# AWS configuration
REGION = os.environ.get("AWS_REGION", "us-west-2")

MODEL_ID = os.environ.get(
    "MODEL_ID",
    "amazon.nova-lite-v1:0"
)

# AWS clients
s3 = boto3.client("s3")

bedrock = boto3.client(
    "bedrock-runtime",
    region_name=REGION
)

# Jinja2 configuration
env = Environment(
    loader=FileSystemLoader(
        str(Path(__file__).resolve().parent)
    ),
    undefined=StrictUndefined
)

template = env.get_template("prompt_template.txt")


def extract_transcript(data):
    """Extract speaker-labeled conversation from Transcribe JSON."""

    results = data.get("results", {})
    items = results.get("items", [])

    conversation = []
    current_speaker = None

    for item in items:

        alternatives = item.get("alternatives", [])

        if not alternatives:
            continue

        content = alternatives[0].get("content", "")

        if not content:
            continue

        if item.get("type") == "punctuation":
            if conversation:
                conversation[-1] += content
            continue

        speaker = item.get("speaker_label", "Unknown")

        if speaker != current_speaker:
            conversation.append(f"{speaker}: {content}")
            current_speaker = speaker
        else:
            conversation[-1] += f" {content}"

    if conversation:
        return "\n".join(conversation)

    # Fallback for transcripts without individual items
    transcripts = results.get("transcripts", [])

    if transcripts:
        text = transcripts[0].get("transcript", "")
        if text.strip():
            return text

    raise ValueError("No transcript content found")


def analyze_conversation(transcript):
    """Analyze a conversation using Amazon Bedrock."""

    prompt = template.render(transcript=transcript)

    response = bedrock.converse(
        modelId=MODEL_ID,
        messages=[
            {
                "role": "user",
                "content": [{"text": prompt}]
            }
        ],
        inferenceConfig={
            "maxTokens": 2048,
            "temperature": 0
        }
    )

    if response.get("stopReason") != "end_turn":
        raise ValueError("Model response did not finish normally")

    content = response["output"]["message"]["content"]

    output = "".join(
        block["text"]
        for block in content
        if "text" in block
    ).strip()

    analysis = json.loads(output)

    required_fields = {
        "summary",
        "sentiment",
        "issues",
        "topics",
        "resolution_status"
    }

    if not isinstance(analysis, dict):
        raise ValueError("Expected a JSON object")

    if not required_fields.issubset(analysis):
        raise ValueError("Missing required analysis fields")

    if not isinstance(analysis["summary"], str):
        raise ValueError("Invalid summary")

    if analysis["sentiment"] not in {
        "positive", "neutral", "negative",
        "mixed", "unknown"
    }:
        raise ValueError("Invalid sentiment")

    if analysis["resolution_status"] not in {
        "resolved", "unresolved", "unknown"
    }:
        raise ValueError("Invalid resolution status")

    for field in ("issues", "topics"):
        if not isinstance(analysis[field], list):
            raise ValueError(f"Invalid {field}")

        if not all(isinstance(x, str) for x in analysis[field]):
            raise ValueError(f"Invalid entries in {field}")

    return analysis


def lambda_handler(event, context):
    """Process transcript files uploaded to Amazon S3."""

    processed = []

    for record in event.get("Records", []):

        bucket = record["s3"]["bucket"]["name"]

        key = unquote_plus(
            record["s3"]["object"]["key"]
        )

        # Process transcript files only
        if not key.endswith("-transcript.json"):
            logger.info("Skipping object: %s", key)
            continue

        logger.info("Processing transcript: %s", key)

        try:
            response = s3.get_object(
                Bucket=bucket,
                Key=key
            )

            data = json.loads(
                response["Body"].read()
            )

            transcript = extract_transcript(data)

            analysis = analyze_conversation(transcript)

            # Preserve the source path to avoid filename collisions
            result_key = (
                "results/"
                + key.removesuffix("-transcript.json")
                + "-analysis.json"
            )

            s3.put_object(
                Bucket=bucket,
                Key=result_key,
                Body=json.dumps(
                    analysis,
                    indent=2,
                    ensure_ascii=False
                ).encode("utf-8"),
                ContentType="application/json"
            )

            logger.info(
                "Analysis saved to: %s",
                result_key
            )

            processed.append(result_key)

        except Exception:
            logger.exception(
                "Failed to process transcript: %s",
                key
            )
            raise

    return {
        "statusCode": 200,
        "processed": processed
    }
