# 🐟 Fish Configuration

A [Fish](https://fishshell.com/) setup for CachyOS. It adds an [fzf](https://github.com/junegunn/fzf) `Tab` picker with a preview, [zoxide](https://github.com/ajeetdsouza/zoxide) as `cd`, [mise](https://mise.jdx.dev/) and Neovim as the default editor.

---

## 📂 Directory Structure

```text
fish/
├── assets/           # Example images used in this README
├── conf.d/
│   └── fzf.fish      # Tab picker (Fish loads it automatically)
├── config.fish       # Main config: CachyOS defaults, PATH, mise, editor, zoxide
├── fish_variables    # Written by Fish itself (do not link or edit by hand)
└── README.md         # Fish module documentation (this file)
```

---

## ✨ Features

### Tab Picker (`conf.d/fzf.fish`)
- Press `Tab` after `cd ` to pick a folder.
- Press `Tab` after `source`, `nvim`, `vim`, `nano`, `cat`, `bat`, `less`, `head`, `tail`, `ls`, `eza`, `cp`, `mv` or `rm` to pick a file or folder.
- Full-screen list with a preview on the right: folder contents one per line, or the file's text.
- Hidden names are listed after the normal ones. Start with `.` to list only hidden ones.
- A typed name with a single match is completed right away.
- Other commands, options, variables, quotes and wildcards use normal Fish completion.

**Pick a folder:** type `cd ` and press `Tab`. The preview shows what is inside the highlighted folder.

![Tab picker after "cd ": the folders fish, kitty, nvim and zsh on the left, and the contents of fish on the right](assets/tab-picker-cd.png)

**Pick a file:** type `nvim fish/` and press `Tab`. Press `Tab` again to move down, and the preview shows the file's text.

![Tab picker after "nvim fish/": config.fish highlighted on the left, and its highlighted source code on the right](assets/tab-picker-file.png)

### Shell (`config.fish`)
- `cd` is zoxide: `cd name` + `Enter` jumps to a folder you visited before, and `cdi` picks one from a list.
- [mise](https://mise.jdx.dev/) is activated for tool and runtime versions.
- `nvim` is the default editor (`$EDITOR`).
- `~/.local/bin` is added to `PATH`.

### From CachyOS
`config.fish` loads `cachyos-config.fish`, which adds among other things:

| Command | What it does |
| :--- | :--- |
| `ls`, `la`, `ll`, `lt`, `l.` | `eza` listings (all, hidden, long, tree, dotfiles only) |
| `..`, `...`, `....` | Go up one, two or three folders |
| `!!`, `!$` | Last command, last argument |
| `history` | History with date and time |
| `backup <file>` | Copy a file to `<file>.bak` |
| `update`, `cleanup` | Update the system, remove orphaned packages |

It also shows `fastfetch` as the greeting, colors man pages with `bat`, and sends a desktop notification when a command longer than 10 seconds finishes in the background.

The [Pure](https://github.com/pure-fish/pure) prompt and bracket auto-pairing come from the `fish-pure-prompt` and `fish-autopair` packages.

---

## ⌨️ Keys Inside the List

| Key | Action |
| :--- | :--- |
| `Tab` | Move down (returns to the top after the last item) |
| `↑` / `↓` | Move up / down |
| `Shift` + `Tab` | Go to the parent folder |
| `Enter` | Open a folder that has something to list, otherwise choose the item |
| `Enter` on `./` | Choose the current folder |
| `Esc` | Close and leave the command line unchanged |

---

## 🚀 Installation & Setup

### Prerequisites
- CachyOS, with Fish 4.0 or newer
- `fzf`, `zoxide`, `eza`, `bat`, `fastfetch`, Neovim and a Nerd Font (for icons)
- `cachyos-fish-config`
- `mise`, installed at `~/.local/bin/mise`

```bash
sudo pacman -S fish fzf zoxide eza bat fastfetch neovim cachyos-fish-config stow
curl https://mise.run | sh
```

> [!NOTE]
> `config.fish` calls mise by its full path, `/home/naklast/.local/bin/mise`. Change it if your username is different.

### Link Configuration

First, move your existing files out of the way:

```bash
mkdir -p ~/.config/fish/conf.d
[ -f ~/.config/fish/config.fish ] && mv ~/.config/fish/config.fish ~/.config/fish/config.fish.bak.$(date +%F)
[ -f ~/.config/fish/conf.d/fzf.fish ] && mv ~/.config/fish/conf.d/fzf.fish ~/.config/fish/conf.d/fzf.fish.bak.$(date +%F)
```

Then use one of these.

#### Using GNU Stow (Recommended)
```bash
cd ~/dotfiles
stow --ignore=fish_variables --ignore=assets fish -t ~/.config/fish
```

#### Using Direct Symlinks
```bash
ln -s ~/dotfiles/fish/config.fish ~/.config/fish/
ln -s ~/dotfiles/fish/conf.d/fzf.fish ~/.config/fish/conf.d/
```

> [!TIP]
> To use only the Tab picker, on any distribution, link just `conf.d/fzf.fish`. It needs Fish 4.0 or newer and `fzf`; `eza` and `bat` are optional.

### Reload Shell
Open a new terminal, or run:
```bash
exec fish
```

---

## 🔧 Customize

- **Picker commands**: edit the `fzf_tab_file_commands` line in `conf.d/fzf.fish`.
- **Greeting**: uncomment the `fish_greeting` function in `config.fish` and put your own commands in it. Leave it empty to turn off `fastfetch`.
- **Editor**: change `set -gx EDITOR nvim` in `config.fish`.
