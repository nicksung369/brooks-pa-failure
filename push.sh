#!/usr/bin/env bash
# 一键: 在当前目录 init git -> commit -> 创建 GitHub repo -> push
# 用法:
#   ./push.sh [repo-name] [public|private]
# 默认:
#   repo-name = brooks-pa-failure
#   visibility = public

set -e

REPO="${1:-brooks-pa-failure}"
VIS="${2:-public}"

if ! command -v gh >/dev/null 2>&1; then
    echo "[!] gh CLI 未安装。请先 brew install gh / apt install gh，并 gh auth login。"
    exit 1
fi

if ! gh auth status >/dev/null 2>&1; then
    echo "[!] gh 未登录。请先运行: gh auth login"
    exit 1
fi

cd "$(dirname "$0")"

# 1. final secret scan (skip self + .git)
echo "[1/5] Scanning for secrets..."
HITS=$(grep -rE "sk-[A-Za-z0-9]{16,}|sk-proj-|ssh-rsa AAAA|BEGIN .*PRIVATE KEY|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{36}" \
    --include='*.py' --include='*.md' --include='*.txt' \
    --exclude='push.sh' . 2>/dev/null || true)
if [ -n "$HITS" ]; then
    echo "[!] 检测到疑似密钥，请先清理:"
    echo "$HITS"
    exit 1
fi

# 2. git init
echo "[2/5] Initializing git..."
if [ ! -d .git ]; then
    git init -b main
fi

# 3. commit
echo "[3/5] Committing..."
git add .
if git diff --cached --quiet; then
    echo "  no changes to commit"
else
    git commit -m "Initial public release: 3-week Brooks PA mechanization postmortem (-210% on 2y BTC/USDT 15m)"
fi

# 4. create repo + push
echo "[4/5] Creating GitHub repo: $REPO ($VIS)..."
DESC="3-week postmortem of mechanizing Al Brooks Price Action: 25 setups + 8 filters + LLM judge → -210% on 2y BTC/USDT 15m. Code, data, and failure evidence open-sourced."
if gh repo view "$REPO" >/dev/null 2>&1; then
    echo "  repo already exists, just pushing..."
    REMOTE=$(gh repo view "$REPO" --json url -q .url 2>/dev/null || echo "")
    if [ -n "$REMOTE" ]; then
        git remote remove origin 2>/dev/null || true
        git remote add origin "$REMOTE.git"
    fi
    git push -u origin main
else
    gh repo create "$REPO" --"$VIS" --description "$DESC" --source=. --remote=origin --push
fi

# 5. done
echo
echo "[5/5] Done!"
echo
URL=$(gh repo view "$REPO" --json url -q .url)
echo "Repo URL: $URL"
echo
echo "Suggested next steps:"
echo "  1. Edit X thread tweet 10 to include the repo URL"
echo "  2. Pin the thread to your X profile"
echo "  3. Edit repo Description / Topics on GitHub for discoverability:"
echo "       brooks-price-action  quant-trading  backtest  overfitting  postmortem  python  bitcoin"
