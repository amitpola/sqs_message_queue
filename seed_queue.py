"""
Python equivalent of message_generator.go
Creates the SQS queue and seeds it with test messages.
"""

import boto3
import json
import os

ENDPOINT = os.getenv("SQS_ENDPOINT", "http://localhost:4566")
REGION = os.getenv("AWS_REGION", "ap-south-1")
QUEUE_NAME = "test-queue"

MESSAGES = [
    # 1. Malformed (not valid JSON)
    "malformed",
    # 2. Route format
    json.dumps({
        "id": 3,
        "mail": "aaa@gmail.com",
        "name": "Mahmoud",
        "surname": "Mahmoudi",
        "route": [
            {"from": "B", "to": "C", "duration": 15, "started_at": "10/10/2022 11:10:00"},
            {"from": "C", "to": "E", "duration": 10, "started_at": "10/10/2022 11:17:15"},
        ],
    }),
    # 3. Locations format
    json.dumps({
        "id": 5,
        "mail": "mmm@nocompany.com",
        "name": "Kacper",
        "surname": "Kacperian",
        "locations": [
            {"location": "F", "timestamp": 1667999699},
            {"location": "G", "timestamp": 1668975653},
        ],
    }),
    # 4. Locations format with extra fields
    json.dumps({
        "id": 6,
        "mail": "kkk@nocompany.com",
        "name": "Tulga",
        "surname": "Khan",
        "age": "25",
        "workplace": "home",
        "locations": [
            {"location": "A", "timestamp": 1667975699},
            {"location": "B", "timestamp": 1667975893},
        ],
    }),
    # 5. Duplicate of message 4 (different workplace, same key fields)
    json.dumps({
        "id": 6,
        "mail": "kkk@nocompany.com",
        "name": "Tulga",
        "surname": "Khan",
        "age": "25",
        "workplace": "office1",
        "locations": [
            {"location": "A", "timestamp": 1667975699},
            {"location": "B", "timestamp": 1667975893},
        ],
    }),
]


def main():
    client = boto3.client(
        "sqs",
        region_name=REGION,
        endpoint_url=ENDPOINT,
        aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID", "test"),
        aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY", "test"),
    )

    print(f"Creating SQS queue [{QUEUE_NAME}]")
    resp = client.create_queue(QueueName=QUEUE_NAME)
    queue_url = resp["QueueUrl"]
    print(f"Queue created, url: {queue_url}")

    entries = [
        {"Id": str(i), "MessageBody": body, "DelaySeconds": 1}
        for i, body in enumerate(MESSAGES)
    ]

    print("Sending messages to the queue...")
    result = client.send_message_batch(QueueUrl=queue_url, Entries=entries)

    failed = result.get("Failed", [])
    if failed:
        for f in failed:
            print(f"Message failed to be sent, reason: {f['Message']}")
        raise SystemExit(f"{len(failed)} messages failed to be sent")

    print(f"Done — {len(result.get('Successful', []))} messages sent.")


if __name__ == "__main__":
    main()
