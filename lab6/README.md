# CCS3308 – Virtualization and Containers
## Lab 6: Kubernetes Fundamentals with Minikube

**Student:** S.S.R. Anuradha
**Student ID:** CIT-24-01-0213
**Batch:** 3E/3C
**Module:** CCS3308 – Virtualization and Containers
**Week:** 7 — Container Orchestration & Kubernetes

---

## Overview

This lab demonstrates core Kubernetes concepts using a local single-node cluster (Minikube). A 4-tier application (Frontend → API → Cache → Database) was deployed entirely from public Docker Hub images, covering Pods, Deployments, Services, StatefulSets, self-healing, scaling, rolling updates/rollbacks, persistence, and observability/troubleshooting.

## Environment

- **OS:** Ubuntu (VMware Workstation VM)
- **Container runtime:** Docker
- **Kubernetes tooling:** Minikube v1.38.1, kubectl, Kubernetes v1.35.1
- **Driver:** Docker driver (`minikube start --driver=docker`)

## Application Architecture

| Tier | Image | Port | Kubernetes Object |
|---|---|---|---|
| Frontend | `nginx:alpine` | 80 | Deployment (3 replicas) + NodePort Service |
| API | `kennethreitz/httpbin` | 80 | Deployment (2 replicas) + ClusterIP Service |
| Cache | `redis:7-alpine` | 6379 | Deployment (1 replica) + ClusterIP Service |
| Database | `postgres:16-alpine` | 5432 | StatefulSet (1 replica) + PVC (1Gi) + Headless Service |

## Repository Structure

```
lab6/
├── k8s/
│   ├── pod-frontend.yaml
│   ├── deployment-frontend.yaml
│   ├── service-frontend.yaml
│   ├── api-deployment.yaml
│   ├── api-service.yaml
│   ├── cache-deployment.yaml
│   ├── cache-service.yaml
│   ├── postgres-statefulset.yaml
│   ├── postgres-service.yaml
│   └── broken-pod.yaml
├── screenshots/
│   ├── task1.1.png
│   ├── task2.1.png
│   ├── task3.1.png
│   ├── task4.1a.png
│   ├── task4.1b.png
│   ├── task4.1c.png
│   ├── task5.1.png
│   ├── task6.1a.png
│   ├── task6.1b.png
│   ├── task7.1.png
│   ├── task7.2a.png
│   ├── task7.2b.png
│   ├── task8.1.png
│   ├── task9.1a.png
│   ├── task9.1b.png
│   └── task10.1.png
├── answers.md
└── README.md
```

## How to Reproduce

```bash
# 1. Start the cluster
minikube start --driver=docker

# 2. Deploy all resources
kubectl apply -f k8s/

# 3. Verify everything is running
kubectl get all

# 4. Access the frontend
minikube service frontend --url

# 5. Clean up
kubectl delete -f k8s/
minikube stop
```

## Summary of Work Completed

| Part | Task | Outcome |
|---|---|---|
| 1 | Explored cluster architecture (control plane vs worker node components) | All `kube-system` pods mapped to their corresponding component |
| 2 | Deployed a standalone Pod (frontend) | Verified via port-forward; confirmed Pods are ephemeral (IP changes on recreate) |
| 3 | Converted to a Deployment (3 replicas) | Demonstrated self-healing — deleted Pod auto-replaced within ~3 seconds |
| 4 | Scaled the Deployment (3 → 5 → 2) | Confirmed independent, on-demand scaling |
| 5 | Exposed frontend via a NodePort Service | Accessed app without port-forward, using a stable Service address |
| 6 | Performed a rolling update and rollback | Verified zero-downtime, gradual Pod replacement and instant rollback |
| 7 | Deployed the full multi-tier app (API, Cache, Database) | All 4 tiers running; internal connectivity verified via a debug Pod |
| 8 | Verified data persistence | Inserted DB row, deleted Pod, confirmed data survived via PVC |
| 9 | Enabled metrics-server; deliberately broke a Pod | Observed `ImagePullBackOff` and diagnosed via Events log |
| 10 | Cleaned up all resources | Confirmed only the default `kubernetes` service remains |

## Key Concepts Demonstrated

- **Ephemeral Pods** — Pod IPs and identities are not stable; Services exist to solve this.
- **Self-healing (control-loop model)** — Deployments continuously reconcile actual state to desired state.
- **Independent scaling** — Each tier scales without affecting others, enabled by Service-based decoupling.
- **Zero-downtime rolling updates** — Kubernetes replaces Pods gradually, unlike Docker Compose.
- **Stateless vs Stateful workloads** — Deployments for interchangeable Pods (frontend/API/cache); StatefulSet + PVC for the database, which needs stable identity and persistent storage.
- **Troubleshooting** — `kubectl describe` and Events logs used to diagnose `ImagePullBackOff`.

## Notes

- All Checkpoint Question answers (Q1–Q9) are documented in `answers.md`.
- Screenshots for every numbered Task (1.1–10.1) are provided in `screenshots/`.

