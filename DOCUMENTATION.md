# DOCUMENTATION — SQS Data Pipeline

## Overview
A Python ETL tool that consumes messages from an AWS SQS queue (via LocalStack),
normalizes them into a unified event structure, and persists them to a PostgreSQL database.

---

## Language Choice: Python 3
Python was chosen because:
- `boto3` is the official and most mature AWS SDK, making SQS integration straightforward
- `psycopg2` is a robust, widely-used PostgreSQL driver
- Python's readability makes the transformation logic easy to follow and maintain
- Fast to iterate on without a compilation step

---

## Build Requirements
- Python 3.10+
- Docker & Docker Compose
- pip

---

## Project Structure
```
.
├── docker-compose.yml   # LocalStack (SQS) + PostgreSQL
├── Makefile
├── run.sh               # Single-command runner
├── requirements.txt
├── DOCUMENTATION.md
└── src/
    ├── main.py          # Entry point
    ├── consumer.py      # Extract: polls & deletes SQS messages
    ├── transformer.py   # Transform: normalizes message formats
    └── db.py            # Load: persists events to PostgreSQL
```

---

## Environment Configuration

Default values work out of the box with `docker-compose`. Override via env vars if needed:

| Variable              | Default              | Description                  |
|-----------------------|----------------------|------------------------------|
| `SQS_ENDPOINT`        | http://localhost:4566| LocalStack SQS URL           |
| `AWS_REGION`          | ap-south-1           | AWS region                   |
| `AWS_ACCESS_KEY_ID`   | test                 | Dummy key for LocalStack      |
| `AWS_SECRET_ACCESS_KEY` | test               | Dummy secret for LocalStack   |
| `DB_HOST`             | localhost            | PostgreSQL host              |
| `DB_PORT`             | 5434                 | PostgreSQL port              |
| `DB_NAME`             | pipeline             | Database name                |
| `DB_USER`             | pipeline             | Database user                |
| `DB_PASSWORD`         | pipeline             | Database password            |

---

## How to Run

### Option 1 — Single command
```bash
chmod +x run.sh
./run.sh
```

### Option 2 — Using Makefile
```bash
make all          # full flow: up + install + generate + run
make up           # only start Docker services
make generate     # only populate the queue
make run          # only run the ETL
make down         # stop services
make clean        # stop services and remove volumes
```

### Option 3 — Step by step
```bash
# 1. Start services
docker-compose up -d

# 2. Install dependencies
pip install -r requirements.txt

# 3. Populate the SQS queue
./message-generators/linux     # or darwin / windows.exe

# 4. Run the pipeline
cd src && python main.py
```

### Optional — Custom queue name
```bash
cd src && python main.py my-custom-queue
```

---

## Output: Unified Event Structure
```json
{
  "id": 3,
  "mail": "aaa@gmail.com",
  "name": "Mahmoud Mahmoudi",
  "trip": {
    "departure": "B",
    "destination": "E",
    "start_date": "2022-10-10 11:10:00",
    "end_date": "2022-10-10 11:27:15"
  }
}
```

---

## Message Formats Handled

### Format 1 — route[]
Uses `from`/`to`/`duration`/`started_at` per leg.
- departure = first leg's `from`
- destination = last leg's `to`
- start_date = first leg's `started_at`
- end_date = last leg's `started_at` + `duration` minutes

### Format 2 — locations[]
Uses `location`/`timestamp` (Unix epoch) per stop.
- departure = first location
- destination = last location
- start_date = first timestamp (converted to UTC datetime)
- end_date = last timestamp (converted to UTC datetime)

---

## Idempotency
The tool can be run multiple times safely. A `UNIQUE` constraint on
`(id, mail, departure, destination, start_date)` combined with `ON CONFLICT DO NOTHING`
ensures no duplicate records are inserted.

Messages are deleted from the queue immediately after processing (including malformed ones),
so the queue is always empty after a successful run.

---

## Challenges
1. **Multiple message formats** — The two formats (route vs locations) required distinct
   parsing logic. Solved by detecting the key presence (`route` vs `locations`) and
   dispatching to format-specific handlers.
2. **Malformed messages** — The generator intentionally sends a non-JSON string. Wrapped
   JSON parsing in try/except to gracefully skip and still delete from the queue.
3. **Timestamp conversion** — Route format uses `dd/mm/yyyy HH:MM:SS` strings while
   locations format uses Unix epoch integers. Both are normalized to `yyyy-mm-dd HH:MM:SS`.
4. **Idempotency** — Running the tool multiple times should not create duplicates.
   Solved with a composite unique key and `ON CONFLICT DO NOTHING` in PostgreSQL.