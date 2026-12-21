#!/bin/sh
# Installs the sidebar sync script and (if you have no config yet) the styling.
# Usage: ./install.sh [--autostart]
set -e
here="$(cd "$(dirname "$0")" && pwd)"
dest="$HOME/.config/herdr"
mkdir -p "$dest"

cp "$here/tree-sync.py" "$dest/tree-sync.py"
chmod +x "$dest/tree-sync.py"
echo "installed $dest/tree-sync.py"

if [ -f "$dest/config.toml" ]; then
  cp "$dest/config.toml" "$dest/config.toml.pre-setup.bak"
  echo "you already have a config.toml (backed up as config.toml.pre-setup.bak)."
  echo "merge the sections from $here/config.snippet.toml into it by hand,"
  echo "then run: herdr config check && herdr server reload-config"
else
  cp "$here/config.snippet.toml" "$dest/config.toml"
  echo "installed $dest/config.toml"
  herdr config check || true
  herdr server reload-config || true
fi

if [ "$1" = "--autostart" ]; then
  plist="$HOME/Library/LaunchAgents/dev.herdr-setup.tree-sync.plist"
  mkdir -p "$HOME/Library/LaunchAgents"
  sed "s|__HOME__|$HOME|g; s|__PYTHON__|$(command -v python3)|g" "$here/tree-sync.plist.template" > "$plist"
  launchctl unload "$plist" 2>/dev/null || true
  launchctl load "$plist"
  echo "autostart enabled ($plist)"
else
  pkill -f tree-sync.py 2>/dev/null || true
  nohup python3 "$dest/tree-sync.py" > "$dest/tree-sync.log" 2>&1 &
  echo "sync started (stops at logout; re-run with --autostart to keep it)"
fi
