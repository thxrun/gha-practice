# EC2 runner setup

How to turn an Ubuntu server on AWS into a GitHub Actions runner for the `deploy` job.
Replace anything in `<angle brackets>`. Never commit real IPs, keys or tokens.

Do steps 1-5 **before** the deploy job reaches the `staging` branch. Without a runner the
job just sits in the queue; without the secret it fails.

## 1. Create the EC2 instance

- Image: Ubuntu Server 24.04 LTS, 64-bit (x86).
- Type: `t3.micro` (1 GB memory) is enough. Check that the console marks it free tier
  eligible for your account, and set a billing alert.
- Security group: allow inbound **SSH (22) from "My IP" only**. Do not open port 8000.
  The runner connects out to GitHub, so it needs no other inbound port.
- IAM role: none. Jobs on the server could use its permissions.

Connect from Git Bash. If your home IP changes later, update the security group rule.

```bash
ssh -i <path-to-key.pem> ubuntu@<ec2-public-ip>
```

## 2. Prepare the server

Run as the `ubuntu` user:

```bash
# A neutral hostname, because the deploy log prints it
sudo hostnamectl set-hostname gha-practice-ec2

# Docker and Docker Compose
sudo apt-get update
sudo apt-get install -y docker.io docker-compose-v2 curl git
sudo docker run --rm hello-world

# 2 GB of swap, so 1 GB of memory does not run out
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
echo "/swapfile none swap sw 0 0" | sudo tee -a /etc/fstab
```

## 3. Create the runner user

```bash
sudo adduser --disabled-password --gecos "" ghrunner
sudo usermod -aG docker ghrunner
```

`ghrunner` has no password and no sudo. But the `docker` group is **effectively root**: anyone
who can start containers can take over the server. So use this server only for this project,
and never let pull request code run on it.

## 4. Register the runner

In GitHub open **Settings > Actions > Runners > New self-hosted runner**, then choose
**Linux** and **x64**. Keep the page open; it has the current download commands.

Switch to the runner user:

```bash
sudo -iu ghrunner
```

1. Run the commands from the page's **Download** section. They create `~/actions-runner`.
2. For **Configure**, use this instead of the page's command, so the token stays out of
   your shell history. Paste the token from the page when asked. It expires after an hour.

```bash
cd ~/actions-runner
./config.sh --url https://github.com/<owner>/<repo> --name gha-practice-ec2 --labels gha-practice-ec2
```

Press Enter to accept the other defaults. Do not run `./run.sh`; a service is used instead.
The label must match `runs-on` in `.github/workflows/staging.yml`.

Go back to the `ubuntu` user and start the service, which also starts again after a reboot:

```bash
exit
sudo bash -c 'cd /home/ghrunner/actions-runner && ./svc.sh install ghrunner && ./svc.sh start'
```

The Runners page should now show `gha-practice-ec2` as **Idle**.

## 5. Add APP_SECRET

In GitHub open **Settings > Secrets and variables > Actions > New repository secret**.

- Name: `APP_SECRET`
- Value: a made-up phrase of 12 or more characters. Do not use a real password.

## 6. First deploy

Merge the pull request into `main`, then from your computer:

```bash
git fetch origin
git push origin origin/main:staging
```

In the **Actions** tab, open the Staging run and look at the `deploy` job:

- "Show which machine this is" prints `gha-practice-ec2`.
- "Check APP_SECRET" prints `APP_SECRET is: ***`.
- "Check /health" prints the commit SHA and `"secret_set": true`.

You can also check on the server with `curl http://127.0.0.1:8000/health`.
It will not open in your browser, because the port is private to the server.

| Problem | Check |
| --- | --- |
| Job stays queued | Is the runner Idle, and does its label match? |
| `APP_SECRET is missing` | Is the secret name exact, and a repository secret? |
| `permission denied` on the Docker socket | Is `ghrunner` in the `docker` group? Then reboot. |
| Bad deploy | `git revert` the commit through a pull request, then push `staging` again. |

## 7. Clean up

Do this when you finish, and always **before making the repo public**: on a public repo,
strangers can open pull requests that try to run code on your runner.

1. In GitHub open **Settings > Actions > Runners > gha-practice-ec2 > Remove** and copy
   the token.
2. On the server, as `ubuntu`, stop the service and remove the runner. Paste the token
   when asked.

```bash
sudo bash -c 'cd /home/ghrunner/actions-runner && ./svc.sh stop && ./svc.sh uninstall'
sudo -iu ghrunner bash -c 'cd ~/actions-runner && ./config.sh remove'
```

3. Check that the runner is gone from the Runners page, and delete `APP_SECRET`.
4. In the AWS console, **terminate** the instance (stopping it still bills for the disk).
   Then check that no volumes or Elastic IPs are left, and delete the key pair and
   security group.
