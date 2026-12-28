# gha-practice

A small practice project that takes a container from a Git push to a running, health-checked
deployment, using GitHub Actions and a self-hosted runner on AWS EC2.

**Status:** complete. The pipeline deployed successfully to EC2 on 2026-12-28. The runner and
server were then removed, so the `deploy` job no longer has a machine to run on.

## How it works

```mermaid
flowchart LR
    PR[Pull request to main] --> B1[Build image] --> T1[Test /health]
    S[Push to staging] --> B2[Build image] --> T2[Test /health] --> P[Push to GHCR] --> D[Deploy on EC2 runner] --> H[Check /health]
```

| Trigger | What runs |
|---|---|
| Any push | [CI](.github/workflows/ci.yml): a simple job that prints run details |
| Pull request to `main` | [Staging](.github/workflows/staging.yml): builds and tests the image, publishes nothing |
| Push to `staging` | Staging: builds, tests, publishes to GitHub Container Registry (GHCR), then deploys |

The app is a tiny Python API. Its `/health` endpoint returns the commit it was built from, so the
pipeline can check that the right version is running, not just that something responds.

## Results

| Goal | Result |
|---|---|
| Run a workflow on every push | Passed |
| Build an image and check its health | Passed, then published to GHCR |
| Deploy with a self-hosted runner | Ran on EC2, and `/health` returned the deployed commit |
| Keep a secret out of the logs | Shown as `***` |
| Clean up | Runner, secret and server removed |

Run links and details are in the [evidence log](docs/evidence.md).

## Design choices

- **Pull request code is kept off the server.** The deploy job runs only from the `staging` branch.
- **Least privilege.** Each job gets only the permissions it needs, and the deploy job can only read.
- **No SSH key in GitHub.** The runner on the server pulls the image itself.
- **Exact versions.** Deployments use the commit SHA tag, not a moving tag.
- **Private port.** The container listens only on `127.0.0.1` on the host.
- **Non-root container** with a built-in health check.

## Run it locally

You need Docker with Compose. In Bash:

```bash
docker build -t gha-practice-api:local .
API_IMAGE=gha-practice-api:local docker compose -f docker-compose-staging.yml up -d --wait
curl http://127.0.0.1:8000/health
```

Expected response:

```json
{"status": "ok", "version": "dev", "secret_set": false}
```

Stop it with:

```bash
API_IMAGE=gha-practice-api:local docker compose -f docker-compose-staging.yml down
```

## Known limits

- There is no automatic rollback. To go back, revert the commit and push `staging` again.
- A push to `staging` leaves the deploy job queued unless a runner is connected.
- Do not connect a self-hosted runner while this repository is public, because strangers could try
  to run code on it through pull requests.

The [runner setup guide](docs/runner-setup.md) covers creating, securing and removing the server.
