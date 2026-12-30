<p align="center"><img src="assets/header.svg" width="100%" alt="M3 Code · GLM quota · Z.ai"></p>

<h1 align="center">GLM quota for M3 Code</h1>

<p align="center">
  <a href="https://github.com/Sunwood-ai-labs/m3code-glm-quota-patch/actions/workflows/ci.yml"><img src="https://github.com/Sunwood-ai-labs/m3code-glm-quota-patch/actions/workflows/ci.yml/badge.svg?branch=main" alt="Patch checks"></a>
  <a href="https://github.com/MiaAI-Lab/m3code/tree/b04a1049af3a1d33ac37f7da6d01d90894575278"><img src="https://img.shields.io/badge/M3_Code-b04a1049-185c57" alt="M3 Code b04a1049"></a>
</p>

<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/English-204453" alt="English"></a>
  <a href="README.ja.md"><img src="https://img.shields.io/badge/日本語-204453" alt="日本語"></a>
  <a href="https://github.com/Sunwood-ai-labs/m3code-glm-quota-patch/tree/main/assets"><img src="https://img.shields.io/badge/Screenshots-216356" alt="Screenshots"></a>
</p>

Open **Usage → Limits** to see how much of your Z.ai allowance remains and when it resets. The patch adds a separate **Z.ai (GLM)** section next to Claude, even when both instances use the same email.

Only the 5-hour and monthly MCP windows are supported. If Z.ai reports just one, only that window appears.

## 📷 GLM in the running M3 Code web app

These captures show the GLM section after **Refresh limits** in a running M3 Code web app, first at desktop width and then at phone width. The custom wallpaper and other local UI changes are not included in this patch. These screenshots show the existing installation, not a fresh installation of the patch.

<p align="center"><img src="assets/glm-desktop.png" width="976" alt="Five-hour GLM and monthly MCP quotas (PC)"></p>

<p align="center"><img src="assets/glm-mobile.png" width="350" alt="Five-hour GLM and monthly MCP quotas (Mobile)"></p>

## 🧩 Apply the patch

From this repository, use Git and Python 3.10+ with a fresh, separate checkout. The patch targets one [M3 Code revision](https://github.com/MiaAI-Lab/m3code/tree/b04a1049af3a1d33ac37f7da6d01d90894575278). It changes source files only. Keep your installed app and personal configuration separate.

~~~sh
git clone https://github.com/MiaAI-Lab/m3code.git m3code
git -C m3code switch --detach b04a1049af3a1d33ac37f7da6d01d90894575278
python quota.py check m3code
python quota.py apply m3code
~~~

For a development build, use the upstream versions of Node.js (26.13.1) and pnpm (12.14.0).

~~~sh
cd m3code
pnpm install --frozen-lockfile
pnpm dev
~~~

## ⚙️ Connect Z.ai

Use an enabled Claude Code instance named `claude_glm` (instance ID). Set `ANTHROPIC_BASE_URL` to `https://api.z.ai/api/anthropic` and supply `ANTHROPIC_AUTH_TOKEN` through that instance’s private environment. Never put a token in this repository. The provider must report ready, authenticated and connected to the Z.ai origin.

The server sends the token only to `https://api.z.ai/api/monitor/usage/quota/limit`. It rejects redirects and limits the request to 4.5 seconds. Avoid conflicting API keys, OAuth tokens and Bedrock, Vertex or Foundry flags in the process environment. The upstream settings reader exposes the base URL but does not expose every possible credential override.

## 📊 Read a result

| Window | Z.ai response | Unit / number |
| --- | --- | --- |
| 5 hours | `TOKENS_LIMIT` or `CREDIT_LIMIT` | 3 / 5 |
| Monthly MCP | `TIME_LIMIT` | 5 / 1 |

Only reported windows appear. If a reset time is missing, the countdown stays blank. An empty result, duplicate window, invalid percentage, expired timestamp, reset more than 32 days away or failed request clears the GLM bars and shows an unknown-quota notice. If the instance is missing or disabled, no GLM section appears. For a configuration notice, check the instance settings and select **Refresh limits**.

## ↩️ Restore

Stop the development process and return to the patch repository. The tool checks the revision and file contents, rejects a second application and refuses to overwrite edits to patched files. Save any later work separately before restoring.

~~~sh
python quota.py restore m3code
python quota.py check m3code
~~~

## 🧪 Verify locally

Use a clean disposable checkout and Node.js 24. The lifecycle test applies the patch, checks the quota module syntax and rejects duplicate application and unsafe restoration, then reverses it.

~~~sh
python scripts/lint_readme_polish.py --repo .
python tests/lifecycle.py m3code
~~~

## 📄 License

[MIT](LICENSE). The patch retains upstream attribution. This is an unofficial extension.
