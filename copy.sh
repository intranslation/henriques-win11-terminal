#!/usr/bin/env bash
DOT="$(cd "$(dirname "$0")" && pwd)"

save() {
  [ -e "$1" ] || { echo "skipped $2 (not found: $1)"; return; }
  mkdir -p "$(dirname "$DOT/$2")"
  cp -r "$1" "$DOT/$2" && echo "saved $2"
}

save ~/.wezterm.lua                     wezterm/.wezterm.lua
save ~/.config/starship.toml           starship/starship.toml
save ~/.config/ttt/settings.json      ttt/settings.json
save ~/.config/ttt/keybindings.json   ttt/keybindings.json
save ~/.config/ttt/themes             ttt/
save "$APPDATA/herdr/config.toml"     herdr/config.toml
save ~/.bashrc                        bash/.bashrc
save ~/.bash_profile                  bash/.bash_profile
save ~/.inputrc                       bash/.inputrc
