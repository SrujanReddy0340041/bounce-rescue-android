#!/usr/bin/env bash
set -euo pipefail

echo "=== Installing Buildozer + Android Build Dependencies (Ubuntu/WSL2) ==="
sudo apt-get update
sudo apt-get install -y git zip unzip openjdk-17-jdk python3-pip autoconf libtool \
  pkg-config zlib1g-dev libncurses5-dev libncursesw5-dev libtinfo5 cmake libffi-dev libssl-dev
pip3 install --user --upgrade buildozer cython

export PATH="$HOME/.local/bin:$PATH"

echo "=== Building Signed/Release Android App Bundle (.aab) ==="
buildozer android release

echo ""
echo "DONE! Look in ./bin/ for your .aab file."
echo "Next, sign it with jarsigner using your release keystore (see generate_keystore.ps1)."
