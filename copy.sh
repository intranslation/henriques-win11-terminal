#!/usr/bin/env bash
DOT="$(cd "$(dirname "$0")" && pwd)"

save() { mkdir -p "$(dirname "$DOT/$2")"; cp -r "$1" "$DOT/$2"; echo "saved $2"; }

save ~/.config/wezterm/wezterm.lua    wezterm/wezterm.lua
save ~/.config/ttt/settings.json      ttt/settings.json
save ~/.config/ttt/keybindings.json   ttt/keybindings.json
save ~/.config/ttt/themes             ttt/
save "$APPDATA/herdr/config.toml"     herdr/config.toml
save ~/.bashrc                        bash/.bashrc
save ~/.bash_profile                  bash/.bash_profile
save ~/.inputrc                       bash/.inputrc
