# Notes App — Docker Deployment

## Deployment Requirements
- Docker Engine v20.10+
- Linux/Ubuntu OS

## Application Description
A Notes web application with two services:
- **notes-web**: Python Flask app (port 5000)
- **notes-db**: PostgreSQL 15 database

Users can add and view notes. Notes are saved permanently using a Docker volume.

## Network and Volume Details
| Resource | Name            | Purpose                          |
|----------|-----------------|----------------------------------|
| Network  | notes-network   | Connects web app to database     |
| Volume   | notes-db-data   | Persists database data           |

## Container List
| Container | Image          | Port | Role         |
|-----------|----------------|------|--------------|
| notes-db  | postgres:15    | 5432 | Database     |
| notes-web | notes-web      | 5000 | Web frontend |

## Instructions

### Prepare the app
./prepare-app.sh

### Start the app
./start-app.sh

### Access the app
Open browser: http://localhost:5000

### Stop the app (data saved)
./stop-app.sh

### Remove everything
./remove-app.sh

## Example Workflow
./prepare-app.sh
Preparing app ...

./start-app.sh
Running app ...
The app is available at http://localhost:5000

./stop-app.sh
Stopping app ...

./remove-app.sh
Removed app.



## Sources
- Flask documentation: https://flask.palletsprojects.com
- PostgreSQL Docker image: https://hub.docker.com/_/postgres
- Python psycopg2 library: https://pypi.org/project/psycopg2/
