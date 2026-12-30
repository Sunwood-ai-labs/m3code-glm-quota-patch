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


**Usage → Limits** で、Z.ai の残量とリセットまでの時間を確認できます。Claude と同じメールアドレスでも、**Z.ai (GLM)** の枠を分けて表示します。

## 📷 表示例

架空のデータを使った Web 画面です。5時間枠は **残り72%** で、リセットまで **2時間15分**。Claude は **残り84%** のままです。

**7d** は週間枠で、Z.ai の応答に含まれるときだけ表示します。画像の数値は例です。5時間枠とMCP月間枠だけが返る場合は、その2枠だけを表示します。[GLM Coding Planの概要](https://docs.z.ai/devpack/overview)と[ZCodeの利用状況ガイド](https://zcode.z.ai/en/docs/usage-stats)もご覧ください。

![PC幅で表示したClaudeとGLMの3つの利用枠](assets/desktop.png)

<p><img src="assets/mobile.png" width="390" alt="スマホ幅390ピクセルで表示した同じ利用枠"></p>


## 🧩 パッチを適用する

Git と Python 3.10 以上を使い、このリポジトリのルートで実行します。[対象のM3 Code](https://github.com/MiaAI-Lab/m3code/tree/b04a1049af3a1d33ac37f7da6d01d90894575278) は下記の版に固定しています。変更するのはソースファイルだけです。普段使うアプリや設定とは別の作業先を用意してください。

~~~sh
git clone https://github.com/MiaAI-Lab/m3code.git m3code
git -C m3code switch --detach b04a1049af3a1d33ac37f7da6d01d90894575278
python quota.py check m3code
python quota.py apply m3code
~~~

開発版を起動する場合は、上流指定の Node.js 26.13.1 と pnpm 12.14.0 を使います。

~~~sh
cd m3code
pnpm install --frozen-lockfile
pnpm dev
~~~

## ⚙️ Z.ai を設定する

Claude Code のインスタンスIDを `claude_glm` にして有効にします。そのインスタンスの環境変数で `ANTHROPIC_BASE_URL` を `https://api.z.ai/api/anthropic` に設定し、`ANTHROPIC_AUTH_TOKEN` は非公開で管理してください。リポジトリにトークンを書き込まないでください。取得には、プロバイダーが起動済み、認証済みで、接続先が Z.ai と判定される必要があります。

サーバーは `https://api.z.ai/api/monitor/usage/quota/limit` に限ってトークンを送ります。リダイレクトを拒否し、4.5秒で取得を打ち切ります。プロセス環境で別のAPIキーやOAuthトークン、Bedrock・Vertex・Foundryの指定を併用しないでください。上流の設定読み込み処理では接続先を確認できますが、認証情報の上書きすべては検出できません。

## 📊 残量とリセットの見方

| 枠 | Z.ai の応答 | unit / number |
| --- | --- | --- |
| 5時間 | `TOKENS_LIMIT` または `CREDIT_LIMIT` | 3 / 5 |
| 週間 | `TOKENS_LIMIT` または `CREDIT_LIMIT` | 6 / 1 |
| MCP月間 | `TIME_LIMIT` | 5 / 1 |

Z.ai が返した枠だけを表示します。**残り0%** は使い切った状態です。リセット時刻がなければ残り時間は空欄です。空の応答、同じ枠の重複、不正な使用率、過去または32日を超えるリセット時刻、通信エラーがあれば、GLMのバーを消して残量不明と表示します。インスタンスが存在しない場合や無効な場合はGLM欄が出ません。設定の警告が出たら、環境変数を確認して **Refresh limits** を押してください。

## ↩️ 元に戻す

開発版を停止し、パッチのリポジトリに戻って実行します。ツールは版とファイル内容を照合し、二重適用や変更済みファイルの上書きを拒否します。適用後に編集した内容は先に別途保存してください。

~~~sh
python quota.py restore m3code
python quota.py check m3code
~~~

## 🧪 手元で検証する

変更のない検証専用の作業先と Node.js 24 を使います。テストはパッチ適用後に二重適用の拒否や架空の応答を検証し、最後に元へ戻します。

~~~sh
python scripts/lint_readme_polish.py --repo . --require-demo
python tests/lifecycle.py m3code
~~~

掲載画像は、パッチ適用後のWebコンポーネントを隔離したChromiumで幅1200・390ピクセルにして撮影しました。上流の更新ボタンをクリックすると、架空のRPC・HTTP応答を通じて5時間枠の残量が72%から46%に変わりました。実アカウントでの取得、デスクトップアプリ全体の起動、ネイティブ版の実機表示は未検証です。

## 📄 ライセンス

[MIT](LICENSE)。上流の著作権表示を保持した非公式の拡張です。
