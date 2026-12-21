local wezterm = require 'wezterm'
local config = wezterm.config_builder()

local act = wezterm.action

config.keys = {
  -- Pass Ctrl+Shift+Arrows through to programs (ttt) instead of pane switching
  { key = 'LeftArrow',  mods = 'CTRL|SHIFT', action = act.DisableDefaultAssignment },
  { key = 'RightArrow', mods = 'CTRL|SHIFT', action = act.DisableDefaultAssignment },
  { key = 'UpArrow',    mods = 'CTRL|SHIFT', action = act.DisableDefaultAssignment },
  { key = 'DownArrow',  mods = 'CTRL|SHIFT', action = act.DisableDefaultAssignment },
}

-- Default shell: Git Bash
config.default_prog = { 'C:\\Program Files\\Git\\bin\\bash.exe', '-l' }

-- Font
config.font = wezterm.font('0xProto Nerd Font')
config.font_size = 12.0

-- Background
config.window_background_opacity = 0.85

-- Others
config.automatically_reload_config = true
config.enable_tab_bar = false
config.window_close_confirmation = "NeverPrompt"
config.window_decorations = "RESIZE"
config.default_cursor_style = "BlinkingBar"
config.color_scheme = "Nord (Gogh)"
config.background = {
  {
    source = {
      Color = "#282c35",
    },
    hsb = {
      hue = 1.0,
      saturation = 1.02,
      brightness = 0.25,
    },
    width = "100%",
    height = "100%",
    opacity = 0.60
  },
  {
    source = { Color = "#282c35" },
    width = "100%",
    height = "100%",
    opacity = 0.55
  }
}

config.audible_bell = 'Disabled'
config.visual_bell = {
  fade_in_duration_ms = 0,
  fade_out_duration_ms = 0,
}

return config
