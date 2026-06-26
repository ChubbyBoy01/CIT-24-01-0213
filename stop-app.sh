#!/bin/bash
echo "Stopping app ..."
docker stop notes-web notes-db
docker rm notes-web notes-db
echo "App stopped. Data is preserved."
