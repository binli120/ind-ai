# jobs/worker.py
import json
import os
import time

import boto3
from dotenv import load_dotenv

from ind_mgt_ai.jobs.job_handlers import (
    handle_consistency,
    handle_embed,
    handle_gap,
    handle_ingest,
    handle_summarize,
)

load_dotenv()
QUEUE_URL = os.getenv("QUEUE_URL")
sqs = boto3.client("sqs")

HANDLERS = {
    "INGEST": handle_ingest,
    "EMBED": handle_embed,
    "SUMMARIZE": handle_summarize,
    "CONSISTENCY": handle_consistency,
    "GAP": handle_gap,
}


def loop():
    while True:
        msgs = sqs.receive_message(
            QueueUrl=QUEUE_URL, MaxNumberOfMessages=5, WaitTimeSeconds=10
        ).get("Messages", [])
        for m in msgs:
            job = json.loads(m["Body"])
            HANDLERS[job["kind"]](job["payload"])
            sqs.delete_message(QueueUrl=QUEUE_URL, ReceiptHandle=m["ReceiptHandle"])
        time.sleep(1)


if __name__ == "__main__":
    loop()
