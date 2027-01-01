#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

python3 -B -m unittest discover -s scripts
formula=jackdimarco/tap/harpoon
cmp Formula/harpoon.rb "$(brew --repository jackdimarco/tap)/Formula/harpoon.rb"
if brew list --versions "$formula" >/dev/null; then
  brew reinstall "$formula"
else
  brew install "$formula"
fi
brew style "$formula"
brew audit "$formula"
brew test "$formula"
harpoon --version
harpoon --demo --k8s ps >/dev/null
