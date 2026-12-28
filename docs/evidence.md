# Evidence log

Raw notes for the final documentation.

| Step | What to prove | Run link | Screenshot / notes |
|---|---|---|---|
| 1. Workflow on push | Green run triggered by a push | [Run 51530367084](https://github.com/thxrun/gha-practice/actions/runs/51530367084) | Passed on `main`, commit `3c3cf06`, event `push` |
| 2. Docker build | Image builds and `/health` responds | [Run 51540053771](https://github.com/thxrun/gha-practice/actions/runs/51540053771) | Passed on `staging`, commit `48dfe99`. `/health` returned `ok` with the same commit SHA, then the image was pushed to GHCR. PR build-only check: [run 51537103454](https://github.com/thxrun/gha-practice/actions/runs/51537103454) |
| 3. Self-hosted runner | Log shows the EC2 hostname | [Run 52260541227](https://github.com/thxrun/gha-practice/actions/runs/52260541227) | `deploy` job passed on `staging`, commit `e00e078`. Log shows `Hostname: gha-practice-ec2`, and `/health` on the server returned `ok` with the same commit SHA |
| 4. Secret | Value appears as `***` | [Run 52260541227](https://github.com/thxrun/gha-practice/actions/runs/52260541227) | Same `deploy` job. Log shows `APP_SECRET is: ***`, and `/health` returned `secret_set: true` |
| 5. Cleanup | Runner removed, EC2 terminated | Not a workflow step | Done on 2026-12-28. GitHub API shows 0 runners and no repository secrets. EC2 instance terminated, with no volumes or Elastic IPs left (checked in the AWS console) |
