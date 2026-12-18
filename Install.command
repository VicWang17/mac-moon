#!/bin/bash
# Double-click to apply, or run with --plan, --verify, --restore, --terminal-only.
set -euo pipefail
cd "$(dirname "$0")"
if [[ $(uname -s) != Darwin ]]; then echo "此安装包需要 macOS。"; exit 1; fi
if [[ $(id -u) = 0 ]]; then echo "请以当前登录用户运行，不要使用 sudo。"; exit 1; fi
export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:$PATH"
# /usr/bin/python3 is provided by Apple's Command Line Tools.
if [[ ! -x /usr/bin/python3 ]] || ! /usr/bin/xcode-select -p >/dev/null 2>&1; then
  if ! command -v python3 >/dev/null || [[ $(command -v python3) == /usr/bin/python3 ]]; then
    echo '请先运行 xcode-select --install，安装完成后重新运行本文件。'
    if [[ $# == 0 || "${1:-}" == --apply ]]; then /usr/bin/xcode-select --install || true; fi
    exit 2
  fi
  PY="$(command -v python3)"
else
  PY=/usr/bin/python3
fi
export PYTHONDONTWRITEBYTECODE=1
if [[ $# == 0 ]]; then set -- --apply; fi
exec "$PY" -I scripts/setup.py "$@"
