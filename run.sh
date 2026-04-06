#!/bin/bash
set -e

echo "Starting services..."
docker-compose up -d
sleep 5   # wait for LocalStack & Postgres to be healthy

echo "Installing dependencies..."
pip install -r requirements.txt

echo "Generating test messages..."
OS=$(uname | tr '[:upper:]' '[:lower:]')
./message-generators/$OS

echo "Running ETL pipeline..."
cd src && python main.py