#!/bin/bash
echo "Removing app ..."
docker stop notes-web notes-db 2>/dev/null
docker rm notes-web notes-db 2>/dev/null
docker rmi notes-web
docker network rm notes-network
docker volume rm notes-db-data
echo "Removed app."
