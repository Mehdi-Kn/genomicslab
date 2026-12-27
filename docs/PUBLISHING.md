# GitHub publishing and local Codex

## First push
Create a new private repository named genomicslab on GitHub, with no initial README, license, or gitignore. Review the local files and license terms first. From the extracted project directory:

```bash
git init -b main
git add .
git commit -m "Initialize GenomicsLab educational foundation"
gh auth login
git remote add origin https://github.com/YOUR_USERNAME/genomicslab.git
git push -u origin main
```

Alternatively, authenticated GitHub CLI can create an empty private repository and push the committed code in a single command: `gh repo create genomicslab --private --source=. --remote=origin --push`. Use only one of these methods.

GitHub Actions should run the full R and Python checks and Quarto render after the first push. Inspect the logs; fix failures before any public release. The Actions workflow prepares results as an artifact.

## Enable public Pages only after review
If your account supports Pages for this repository's visibility and you are ready to publish, choose Settings → Pages → GitHub Actions as the deployment source. In Settings → Secrets and variables → Actions, create a repository **variable** named PUBLISH_SITE with value true, then rerun the workflow. Until that variable is explicitly set, the workflow validates but does not publish.

## Repository-scoped AI access
For ChatGPT's GitHub connection, grant access only to genomicslab. If it is newly created after your initial connection, adjust the GitHub app's repository selection. The owner should retain control of repository visibility, access or security settings, and releases.

A local Codex session can be started in this project folder after installing Codex and authenticating GitHub CLI. No whole-computer admin access is necessary. Approve external network commands as required, use pull requests, and never paste a GitHub token into a chat or commit it.

## GitHub profile
Create or use the GitHub profile repository named exactly as your username. Copy and personalize profile/README.md after reviewing the text, add the confirmed project URL, then pin the published GenomicsLab repository. Do not modify an existing profile without checking its current content.
