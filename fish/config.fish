source /usr/share/cachyos-fish-config/cachyos-config.fish

# overwrite greeting
# potentially disabling fastfetch
#function fish_greeting
#    # smth smth
#end
export PATH="$HOME/.local/bin:$PATH"
/home/naklast/.local/bin/mise activate fish | source

# default editor
set -gx EDITOR nvim

# Initialize zoxide after setting the variable
zoxide init fish --cmd cd | source

# use bat when typing cat
alias cat='bat'
