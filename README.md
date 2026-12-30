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

## 📷 What the limits look like

The web UI below uses fictional data. The 5-hour window has **72% left** and resets in **2h 15m**. Claude stays at **84%**.

**7d** is the weekly allowance. It appears only when Z.ai returns it. The figures below are examples. A two-window response shows just 5h and monthly MCP. See the [GLM Coding Plan](https://docs.z.ai/devpack/overview) and [ZCode usage guide](https://zcode.z.ai/en/docs/usage-stats).

![Desktop view of Claude and three independent GLM windows](assets/desktop.png)

<p><img src="assets/mobile.png" width="390" alt="The same Limits screen at a web viewport of 390 pixels"></p>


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
| Weekly | `TOKENS_LIMIT` or `CREDIT_LIMIT` | 6 / 1 |
| Monthly MCP | `TIME_LIMIT` | 5 / 1 |

Only reported windows appear. **0% left** means the allowance is exhausted. If a reset time is missing, the countdown stays blank. An empty result, duplicate window, invalid percentage, expired timestamp, reset more than 32 days away or failed request clears the GLM bars and shows an unknown-quota notice. If the instance is missing or disabled, no GLM section appears. For a configuration notice, check the instance settings and select **Refresh limits**.

## ↩️ Restore

Stop the development process and return to the patch repository. The tool checks the revision and file contents, rejects a second application and refuses to overwrite edits to patched files. Save any later work separately before restoring.

~~~sh
python quota.py restore m3code
python quota.py check m3code
~~~

## 🧪 Verify locally

Use a clean disposable checkout and Node.js 24. The lifecycle test applies the patch, tests rejection paths and synthetic responses, then reverses it.

~~~sh
python scripts/lint_readme_polish.py --repo . --require-demo
python tests/lifecycle.py m3code
~~~

The screenshots show the patched web components in isolated Chromium at 1200 and 390 pixels. Clicking the upstream refresh control in the test harness changed the 5-hour balance from 72% to 46% through a simulated RPC and HTTP response. Live Z.ai accounts, a complete desktop launch and native mobile rendering were outside this test.

## 📄 License

[MIT](LICENSE). The patch retains upstream attribution. This is an unofficial extension.
