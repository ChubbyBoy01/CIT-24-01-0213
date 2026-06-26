#!/bin/bash
echo "Running app ..."

docker run -d \
  --name notes-db \
  --network notes-network \
  --restart unless-stopped \
  -v notes-db-data:/var/lib/postgresql/data \
  -e POSTGRES_DB=notesdb \
  -e POSTGRES_USER=admin \
  -e POSTGRES_PASSWORD=secret123 \
  postgres:15

echo "Waiting for database to be ready..."
sleep 6

docker run -d \
  --name notes-web \
  --network notes-network \
  --restart unless-stopped \
  -p 5000:5000 \
  -e DB_HOST=notes-db \
  -e DB_NAME=notesdb \
  -e DB_USER=admin \
  -e DB_PASS=secret123 \
  notes-web

echo "The app is available at http://localhost:5000"
