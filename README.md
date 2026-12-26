# 🛠️ NakLast Dotfiles

Personal dotfiles and environment configurations tailored for a sleek, unified, and high-performance Linux and Wayland desktop experience.

It covers the terminal, editor and shell, with [Claude Code](https://claude.com/claude-code) support built into the terminal.

---

## 📂 Repository Structure

```text
.
├── kitty/                   # Kitty terminal configuration with Claude Code support
│   ├── kitty.conf           # Main configuration (window, font, tab bar, imports)
│   ├── binds/               # Custom keybindings and "run Claude here"
│   ├── tabs/                # Tab titles, AI status and Claude usage bars
│   ├── themes/              # Noctalia colors
│   └── README.md            # Detailed Kitty documentation
├── nvim/                    # Neovim (LazyVim) IDE configuration
│   ├── init.lua             # Entrypoint bootstrapping lazy.nvim
│   ├── lazyvim.json         # Enabled LazyVim extras and version lock
│   ├── lazy-lock.json       # Pinned plugin commits for reproducible setups
│   ├── stylua.toml          # Lua code formatting configuration
│   ├── .neoconf.json        # Neoconf local configuration
│   ├── lua/                 # Config modules and plugin specifications
│   └── README.md            # Detailed Neovim documentation
├── zsh/                     # Zsh shell configuration
│   ├── .zshrc               # Main Zsh configuration (Oh My Zsh, aliases, tool paths)
│   ├── .p10k.zsh            # Powerlevel10k prompt customization
│   ├── .zshenv              # Environment variables (Cargo, Go)
│   └── README.md            # Detailed Zsh documentation
└── README.md                # Repository index & setup guide (this file)
```

---

## 📦 Modules

| Module | Description | Documentation |
| :--- | :--- | :--- |
| **🐱 Kitty** | Fast, GPU-accelerated terminal with a vertical tab bar that shows Claude Code's status, plan usage bars, a shortcut to run Claude in the current folder, cursor trail, and transparency. | [kitty/README.md](kitty/README.md) |
| **💤 Neovim** | Modern LazyVim-based development environment with LSP, Snacks.nvim explorer, Antigravity AI assistant, and rich language support. | [nvim/README.md](nvim/README.md) |
| **🐚 Zsh** | Fast, interactive shell with Oh My Zsh, Powerlevel10k theme, autosuggestions, syntax highlighting, and CLI tool integrations. | [zsh/README.md](zsh/README.md) |

---

## 🎨 Unified Design System & Synergy

All configurations are crafted to work together harmoniously:

- **Theme**: Kitty takes its colors from [Noctalia](https://github.com/noctalia-dev/noctalia), with `0.6` background opacity. Neovim uses [Catppuccin Mocha](https://github.com/catppuccin/nvim) with a transparent background, so Kitty's background shows through.
- **Typography**: Kitty uses the default monospace font. A Nerd Font, such as [JetBrainsMono Nerd Font](https://www.nerdfonts.com/font-downloads), is recommended for Neovim and Zsh icons.
- **Claude Code**: Kitty shows each tab's AI status and your plan usage, and `Ctrl + Alt + Shift + F9` (or the Copilot key with Hyprland) runs Claude in the current folder. See [Claude Code Support](kitty/README.md#-claude-code-support).
- **Keyboard**:
  - `Ctrl + Shift + H` & `Ctrl + Shift + L` are Kitty defaults, so they don't reach Neovim for buffer switching. See [how to pass them through](kitty/README.md#neovim-buffer-switching).
  - Native undercurl escape codes enabled in Neovim display curly diagnostic underlines in Kitty.

---

## 📋 Prerequisites

To run these configurations, ensure the following core tools are installed:

- **Terminal**: [Kitty Terminal](https://sw.kovidgoyal.net/kitty/) >= `0.50.0`
- **AI**: [Claude Code](https://claude.com/claude-code), for Kitty's Claude features
- **Editor**: [Neovim](https://neovim.io/) >= `0.10.0`
- **Shell**: [Zsh](https://www.zsh.org/) & [Oh My Zsh](https://ohmyz.sh/); [Fish](https://fishshell.com/), which Kitty uses to run Claude in a new tab
- **Font**: [JetBrainsMono Nerd Font](https://www.nerdfonts.com/font-downloads) (v3.0+)
- **System Tools**: `git`, `ripgrep`, `fd-find`, `build-essential` / `gcc`, `bat`, `fzf`, `stow`
- **Runtimes**: Node.js (>= 18), Python 3 & `python3-venv`

### Quick Install (Ubuntu / Debian)
```bash
sudo apt update
sudo apt install -y zsh kitty neovim git ripgrep fd-find build-essential python3 python3-venv nodejs npm stow bat fzf
```

Your distribution's `kitty` package may be older than `0.50.0`. Check with `kitty --version`, and use the [official installer](https://sw.kovidgoyal.net/kitty/binary/) if needed.

---

## 🚀 Installation & Setup

### 1. Clone the Repository
```bash
git clone https://github.com/NakLast/dotfiles.git ~/dotfiles
cd ~/dotfiles
```

### 2. Manage Configurations

#### Method A: Using GNU Stow (Recommended)
Stow creates and manages symlinks automatically:

```bash
# Link Zsh configuration
stow zsh -t ~

# Link Kitty configuration
mkdir -p ~/.config/kitty
stow kitty -t ~/.config/kitty

# Link Neovim configuration
mkdir -p ~/.config/nvim
stow nvim -t ~/.config/nvim
```

#### Method B: Direct Symbolic Links
Alternatively, create manual symlinks:

```bash
# Backup existing configs if present
[ -f ~/.zshrc ] && mv ~/.zshrc ~/.zshrc.bak.$(date +%F)
[ -f ~/.p10k.zsh ] && mv ~/.p10k.zsh ~/.p10k.zsh.bak.$(date +%F)
[ -f ~/.zshenv ] && mv ~/.zshenv ~/.zshenv.bak.$(date +%F)
[ -d ~/.config/kitty ] && mv ~/.config/kitty ~/.config/kitty.bak.$(date +%F)
[ -d ~/.config/nvim ] && mv ~/.config/nvim ~/.config/nvim.bak.$(date +%F)

# Create symlinks
ln -s ~/dotfiles/zsh/.zshrc ~/.zshrc
ln -s ~/dotfiles/zsh/.p10k.zsh ~/.p10k.zsh
ln -s ~/dotfiles/zsh/.zshenv ~/.zshenv
ln -s ~/dotfiles/kitty ~/.config/kitty
ln -s ~/dotfiles/nvim ~/.config/nvim
```

### 3. Connect Claude Code to Kitty
The usage bars need a `statusLine` entry in `~/.claude/settings.json`. See [Connect Claude Code](kitty/README.md#2-connect-claude-code).

### 4. Launch & Verify
- **Zsh**: Reload your shell session with `source ~/.zshrc`.
- **Kitty**: Restart Kitty, run `claude`, and check that the tab shows its status.
- **Neovim**: Open `nvim`. Plugins and Tree-sitter parsers will bootstrap automatically on first launch. Run `:checkhealth` to verify tool installations.

---

## 📌 Roadmap
- [x] Shell configuration (Zsh with Oh My Zsh & Powerlevel10k)
- [ ] Wayland Compositor / Window Manager (`Hyprland` / `Waybar`)
- [ ] Terminal multiplexer (`tmux` / `zellij`)
- [ ] Git & Lazygit configuration

---

## 📄 License
This repository is open-source and released under the [MIT License](LICENSE).
