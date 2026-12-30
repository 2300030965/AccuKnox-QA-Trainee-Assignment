# Wisecow on Kubernetes

This independent implementation of [nyrahul/wisecow](https://github.com/nyrahul/wisecow) keeps the Bash fortune-to-cowsay pipeline and port 4499. Python handles concurrent HTTP requests, HTML escaping and health checks in place of the original netcat loop. It is not a clone of the upstream repository.

## Run locally

From this folder with Docker in Linux container mode, run

    docker build -t wisecow:local .
    docker run --rm --read-only -p 127.0.0.1:4499:4499 wisecow:local

Open http://127.0.0.1:4499/ and refresh for a new fortune. The root readiness check exercises the actual commands. The /healthz liveness check only checks the server.

## Problem 2 — objectives 3 and 4

Use Python 3.10+ without additional packages. In a second terminal run

    python -m unittest discover -s tests -v
    python scripts/analyze.py tests/sample.log --top 3
    python scripts/health.py http://127.0.0.1:4499/ --timeout 5

The analyzer reads Apache or Nginx common and combined logs, ignores query strings and counts malformed lines separately. The sample has three requests, one 404 and two visits to /. The checker follows redirects and verifies HTTPS certificates. Final 2xx returns UP and exit 0. Other statuses, timeouts and connection failures return DOWN and exit 1. Schedule repeated checks with cron for continuous monitoring.

## Cluster setup

Use a cluster with Traefik configured for HTTPS on websecure and HTTP redirection to HTTPS. Replace both wisecow.example.com entries in k8s/ingress.yaml with your DNS name and point DNS to the ingress address. TLS terminates at Traefik. Internal traffic to the ClusterIP service uses HTTP.

Check the target context before creating resources. Supply a trusted certificate chain and matching private key from outside this repository.

    kubectl config current-context
    kubectl create namespace wisecow
    kubectl -n wisecow create secret tls wisecow-tls --cert=/path/fullchain.pem --key=/path/privkey.pem
    kubectl kustomize k8s

Renew the secret before certificate expiry. For a local kind cluster with the image built above, run

    kind load docker-image wisecow:local
    kubectl apply -k k8s
    kubectl -n wisecow rollout status deployment/wisecow
    kubectl -n wisecow port-forward service/wisecow 8080:80

Test http://127.0.0.1:8080/ in another terminal. Port forwarding bypasses TLS. Test the actual ingress separately with python scripts/health.py https://YOUR_HOST/.

## GitHub Actions

Publish this folder as the repository root. Confirm the required visibility first. Keep credentials outside Git. Pull requests run tests and a container smoke test. Branch pushes and manual runs also publish ghcr.io/owner/repository with the commit SHA tag using GITHUB_TOKEN. Allow Actions package writes.

1. Run once with deployment disabled. Make the GHCR package publicly readable or configure a registry pull secret on the default service account in the wisecow namespace. Repository and package visibility are independent.
2. Create a protected production environment limited to main. Set its KUBE_CONFIG_B64 secret to a base64-encoded standalone kubeconfig with embedded CA and namespace-scoped credentials. The runner needs access to the API and HTTPS site. Grant get, list, watch, create and patch for deployments, services and ingresses within wisecow.
3. Set the repository variable DEPLOY_ENABLED to true and run the workflow on main. Each subsequent successful main build deploys the pushed digest, waits for rollout and checks the cow over trusted HTTPS.
4. Inspect failures with kubectl -n wisecow get pods,svc,ingress and kubectl -n wisecow logs deployment/wisecow. To restore the previous deployment use kubectl -n wisecow rollout undo deployment/wisecow and revert the failing change in Git before another release.
