# herdr sidebar setup

A Gruvbox-styled herdr sidebar:

- **Spaces block:** each workspace with its branch, a red `▲ N waiting` counter, and its agents as a tree
  (state glyph, time in state, title, tab number, model and context size).
- **Second block:** CPU and RAM bars, commits today, agent counts, open terminals, tabs and spaces.
- **Tab bar** at the bottom with zoom, hostname and a clock on the right.

## Files

| File | Purpose |
| --- | --- |
| `config.snippet.toml` | herdr config: theme, sidebar layouts, tab bar |
| `tree-sync.py` | background script that feeds the tree and metrics into the sidebar (every 2 s) |
| `install.sh` | copies the files into `~/.config/herdr/` and starts the script |
| `tree-sync.plist.template` | launchd template used by `--autostart` |

## Requirements

- herdr 0.9.5 or newer
- Python 3
- macOS (the metrics use `top`, `vm_stat` and `sysctl`; the model and context line reads Claude Code transcripts under `~/.claude/projects/`)

## Install

```sh
./install.sh              # run the sync until logout
./install.sh --autostart  # also start it at every login (launchd)
```

If you already have a `~/.config/herdr/config.toml`, the installer backs it up and leaves it alone.
Merge the sections from `config.snippet.toml` yourself, then:

```sh
herdr config check && herdr server reload-config
```

## Limits

- The sidebar is capped at 16 rows per block: each space shows at most 4 agents.
- The second block's header still says "agents" (herdr fixes it), and the metrics ride on one agent pane,
  so they disappear when no agent is running.
- If the sync script stops, its values expire after 10 seconds and the extra rows empty out.
- The commit counter uses your local `git config user.name`.

## Uninstall

```sh
pkill -f tree-sync.py
launchctl unload ~/Library/LaunchAgents/dev.herdr-setup.tree-sync.plist 2>/dev/null
rm ~/Library/LaunchAgents/dev.herdr-setup.tree-sync.plist ~/.config/herdr/tree-sync.py
```
Then restore your old config.
