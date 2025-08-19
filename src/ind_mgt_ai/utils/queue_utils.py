import json
import os

import boto3
from dotenv import load_dotenv

load_dotenv()
QUEUE_URL = os.getenv("QUEUE_URL")

sqs = boto3.resource("sqs")


def get_sqs_queue(queue_name: str) -> boto3.resource:
    return sqs.get_queue_by_name(QueueName=queue_name)


async def enqueue_to_queue(kind: str, payload: dict) -> None:
    body = json.dumps({"kind": kind, "payload": payload})
    sqs.send_message(QueueUrl=QUEUE_URL, MessageBody=body, MessageGroupId=payload["tenant"])
