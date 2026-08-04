## Task 1.2 — Component Mapping Table

| Pod Name | Component | Control Plane / Worker | Role |
|---|---|---|---|
| kube-apiserver-minikube | API Server | Control Plane | Receives kubectl requests |
| etcd-minikube | etcd | Control Plane | Stores cluster state/config |
| kube-scheduler-minikube | Scheduler | Control Plane | Decides which node runs new Pods |
| kube-controller-manager-minikube | Controller Manager | Control Plane | Reconciles actual vs desired state |
| kube-proxy-qs5h6 | kube-proxy | Worker Node | Handles Pod networking/traffic |
| coredns-7d764666f9-jhqm2 | CoreDNS | Add-on | DNS resolution inside cluster |
| storage-provisioner | Minikube add-on | Add-on | Auto-provisions local storage |

**Missing component:** kubelet and the container runtime don't show up as pods in this list. That makes sense once you think about it, kubelet is actually the thing that creates and manages pods in the first place, so it can't really be a pod itself. Same goes for the container runtime, it's just a background process that kubelet calls whenever it needs to actually run a container.


## Checkpoint Q1

Basically the control plane is where all the decisions get made. It doesn't actually run any of the applications, it just figures out what should happen. The API Server is the one that takes in every kubectl command I type, etcd keeps track of the cluster's current state, the Scheduler picks which node a new pod should go on, and the Controller Manager keeps comparing what's actually happening to what should be happening and fixes it if there's a difference.

The worker node is where all the real work actually happens. That's where the pods and containers actually run. kubelet is in charge of managing pods on that node, so starting them, stopping them, checking on them, following whatever instructions come from the control plane. kube-proxy deals with the networking side of things, and Docker is what actually runs the containers.

So basically control plane decides, worker node does the work. In my Minikube setup both of these are technically running on the same VM since it's just one node, but they're still logically two separate things. That's why I can see kube-apiserver, etcd, scheduler and controller-manager pods sitting right next to kube-proxy in the kube-system namespace even though there's only one node.


## Checkpoint Q2

Yeah, the IP changed after I deleted the pod and brought it back up from the same yaml file. This is basically what the lecture meant by pods being "ephemeral", they're not something permanent that sticks around. Every time a pod gets created, even from the exact same manifest, Kubernetes just hands it a fresh IP. The pod doesn't have some fixed identity attached to that IP, so if it dies or gets deleted, whatever replaces it is treated as a totally new pod, not the old one coming back. That's basically the whole reason Services exist in the first place, so there's one stable address that doesn't change even when the pods behind it do.


## Checkpoint Q3

I deleted one pod out of the three replicas in the frontend deployment (frontend-9d6559d7-qvqzf) and immediately ran kubectl get pods -w to watch what happened. A new pod (frontend-9d6559d7-hqqcs) showed up and was Running again in about 3 seconds. Walking through what actually happened here using the control loop idea from the lecture:

1. **Desired State** — the deployment yaml says replicas: 3, and that gets stored in etcd as the target for the ReplicaSet.
2. **Controller watches** — the ReplicaSet controller is constantly checking the actual pods that match the app: frontend label.
3. **Actual State changes** — as soon as I ran the delete command, the pod count dropped from 3 down to 2.
4. **Gap Detected** — the controller noticed almost instantly that there was a mismatch, 3 wanted but only 2 there.
5. **Reconcile** — it immediately spun up a new pod to bring the count back to 3. The Scheduler put it on the minikube node and kubelet pulled the nginx:alpine image and got the container running, all within about 3 seconds.

This basically proves that a deployment is actively watching and enforcing its desired state all the time, which a plain standalone pod just doesn't do on its own.


## Checkpoint Q4

I scaled the frontend deployment from 3 up to 5 and then back down to 2 using kubectl scale, and watched it happen live. Scaling up created two new pods (frontend-9d6559d7-7854f and frontend-9d6559d7-rc4zc) within about 15 seconds, and the original three didn't get touched at all. Scaling back down removed three pods and left two running, again without touching anything else in the cluster.

Once the database gets deployed on its own as a StatefulSet later in Part 7, the frontend deployment stays totally separate from it. Each tier, frontend, API, cache, database, is its own Kubernetes object with its own manifest, its own replica count, its own lifecycle basically. Scaling the frontend only changes how many frontend pods exist, it doesn't touch the API deployment, the Redis cache deployment, or the Postgres StatefulSet in any way.

The reason this works is because everything is connected through Services instead of hardcoded pod references. So the frontend (or the API tier) just talks to a Service name like api-service or cache-service, not a specific pod's IP. As long as that Service still points to healthy pods behind it, the frontend can scale to whatever number without needing to touch or restart the database or any other tier. This lines up with what the lecture said about each service in a multi-container app being able to scale on its own.


## Checkpoint Q5

Accessing a pod through port-forward in Part 2 is basically just a temporary manual tunnel from my machine straight to one specific pod, using its exact name. That tunnel only exists while the kubectl port-forward command is still running in my terminal, and it's tied to exactly one pod, so if that pod dies or gets replaced, the tunnel just breaks and I'd have to manually reconnect it to whatever the new pod is called.

Going through a Service in Part 5 works completely differently. The frontend Service has its own name and its own stable IP that never changes, and it uses a label selector (app: frontend) to automatically find and send traffic to whatever pods currently match that label, no matter how many there are or what their individual IPs happen to be. When I ran minikube service frontend --url, I got a working URL without needing any manual tunnel running in the background.

Services matter exactly because pods are ephemeral. Since pod IPs change every single time a pod gets deleted and recreated (which I saw happen in Checkpoint Q2), there's really no way anything inside or outside the cluster could reliably reach a pod directly by IP. A Service fixes this by giving the whole group of pods one address that stays the same, and it keeps updating its internal routing (through kube-proxy) as pods come and go, so traffic always ends up somewhere healthy without anyone needing to track individual pod IPs.


## Checkpoint Q6

The lecture mentioned that Docker Compose can't really do rolling updates, automatic rollback, or self-healing on its own, it just treats containers as one big all-or-nothing unit. Updating an image in Compose usually means running docker compose up again, which recreates the containers and causes downtime, there's no real way to swap containers out gradually while keeping things up and running.

With the Kubernetes deployment though, running kubectl set image deployment/frontend frontend=nginx:1.27-alpine kicked off a rolling update. Watching the rollout status, I could actually see it happening step by step, first "1 out of 2 new replicas have been updated", then "1 old replicas are pending termination", and finally "successfully rolled out". So Kubernetes was clearly replacing pods one at a time instead of all at once, meaning the service stayed available the whole time.

Rolling back was just as easy, kubectl rollout undo instantly took the deployment back to the previous image (nginx:alpine), which I confirmed with kubectl describe deployment frontend, and rollout status again said "successfully rolled out". Kubernetes keeps track of this automatically through its revision history, so I didn't even have to remember or type out the old image tag myself.

Doing something similar safely in Docker Compose would mean manually writing down the old image tag somewhere, editing the compose file by hand, and restarting everything, with actual downtime and no automatic checking that things are healthy before moving on. Kubernetes just handles all of that on its own through the deployment controller, which is basically the exact orchestration feature the lecture said Compose doesn't have.


## Checkpoint Q7

The frontend and API tiers use a deployment because they're stateless, every pod is basically interchangeable and none of them are holding onto any unique data, so any replica can handle any request. That's also why kubectl scale just worked instantly for the frontend back in Part 4 without needing any special setup, pods can get created, killed, or replaced in whatever order with random generated names (like frontend-9d6559d7-5sgcx) and it doesn't actually matter for how the app works.

The database tier needed a StatefulSet instead because it's stateful. I actually saw this directly, the pod is called postgres-0, a fixed and predictable name instead of the random ones deployments generate, and it stays connected to the same PersistentVolumeClaim even after restarts, which is exactly what let the data survive when I deleted the pod in Part 8. StatefulSets also guarantee that pods get created and scaled in order (pod-0 before pod-1 and so on), which matters for databases since replicas often need to figure out leader and follower roles in a specific order, something a deployment doesn't guarantee since its pods can start in any order or all at once.

I also noticed this difference when I looked up postgres-service with nslookup. Since it's a headless service (clusterIP: None), which StatefulSets need, the lookup resolved straight to the pod's own IP (10.244.0.33) instead of a normal virtual ClusterIP, unlike cache-service, which resolved to an actual ClusterIP (10.96.39.171). This basically confirms that StatefulSet pods are meant to be individually reachable, which makes sense for something stateful like a database, while deployment-based services intentionally hide individual pod identities behind one shared IP since those pods are interchangeable anyway.


## Checkpoint Q8

No, if postgres had just been a regular deployment without a PersistentVolumeClaim, the data wouldn't have survived. A normal deployment's pods use ephemeral storage by default, so anything written inside the container (including the actual database files) only exists as long as that specific container is alive. Once the pod gets deleted, its whole filesystem gets wiped along with it, and whatever replaces it starts from scratch with zero memory of what was there before.

I actually tested this out myself, I inserted a row ("lab6 test row") into a demo table, deleted the postgres-0 pod, watched Kubernetes bring it back up (Running again within about 9 seconds), and then queried the table again, and the row was still sitting there. The only reason this worked is because the StatefulSet's volumeClaimTemplate created a PersistentVolumeClaim (postgres-storage) that exists completely separately from any single pod's lifecycle. That PVC is bound to actual storage on the node, and since StatefulSets reuse the exact same pod name and reattach the same PVC, when postgres-0 came back it mounted the same volume at /var/lib/postgresql/data again, so PostgreSQL just found its old data files right where it left them.

This is basically why the lecture draws a line between stateless deployments and stateful StatefulSet+PVC setups, anything that needs to hang onto data across pod restarts needs storage tied to a stable identity, not just a deployment's throwaway, interchangeable pods.


## Checkpoint Q9

The broken pod ended up showing ImagePullBackOff as its status (it briefly showed ErrImagePull right before that). That's not actually one of the four statuses the lecture explicitly listed (Running / Pending / CrashLoopBackOff / OOMKilled), it's a related one but not exactly the same thing.

Looking at the Events section from kubectl describe pod, Kubernetes first tried pulling nginx:definitely-not-a-real-tag and failed because that tag just doesn't exist on Docker Hub (it said manifest unknown / not found). After that first failure, which showed up as ErrImagePull, Kubernetes didn't just give up, it went into a retry loop with backoff, which is basically what ImagePullBackOff means, it's deliberately waiting longer between each retry instead of just repeatedly hammering the registry over and over.

This is pretty similar conceptually to CrashLoopBackOff, which was covered in the lecture, both are cases of Kubernetes automatically retrying something that's failing but backing off more each time instead of just giving up completely. The difference is what's actually failing, CrashLoopBackOff means the container does start but then keeps crashing, while ImagePullBackOff means the container never even gets to start because the image itself could never be downloaded in the first place. Both of these really come back to the same control loop idea from Part 3, Kubernetes keeps trying to bring actual state in line with desired state, just slowing down the retries so it doesn't waste resources on something that clearly isn't fixing itself.
