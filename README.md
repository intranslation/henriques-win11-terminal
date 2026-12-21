# dotfiles

Config files for my Windows 11 terminal setup.

## What's here

| Folder | Tool | Live location |
| --- | --- | --- |
| `bash/` | Git Bash, with the [Starship](https://starship.rs) prompt | `~/.bashrc`, `~/.bash_profile`, `~/.inputrc` |
| `herdr/` | herdr, a terminal workspace manager for AI coding agents | `%APPDATA%\herdr\config.toml` |
| `ttt/` | ttt, a terminal text editor, with the `19-synthwave` theme | `~/.config/ttt/` |
| `wezterm/` | [WezTerm](https://wezterm.org), the terminal emulator | `~/.wezterm.lua` |
| `starship/` | Starship prompt config | `~/.config/starship.toml` |

## Saving changes

The files here are copies, not symlinks. After changing a live config, run this from Git Bash to copy it into the repo:

```bash
./copy.sh
```

Then review with `git diff` and commit.

## Restoring

`copy.sh` only copies from the machine to the repo. To set up a new machine, install [Git for Windows](https://gitforwindows.org), WezTerm, Starship, herdr and ttt, then run this from the repo root in Git Bash. It overwrites any existing configs.

```bash
mkdir -p ~/.config/ttt "$APPDATA/herdr"
cp bash/.bashrc bash/.bash_profile bash/.inputrc ~/
cp wezterm/.wezterm.lua ~/
cp starship/starship.toml ~/.config/
cp herdr/config.toml "$APPDATA/herdr/"
cp -r ttt/. ~/.config/ttt/
```

herdr's config expects Git Bash at `C:\Program Files\Git\bin\bash.exe`.

The ttt config also uses these language servers and formatters, if you want them: `bash-language-server`, `marksman`, `pyright`, `prettier`, `shfmt`, `stylua`.
