#!/bin/bash
echo "Preparing app ..."
docker build -t notes-web ./app
docker network create notes-network
docker volume create notes-db-data
echo "App prepared successfully."
