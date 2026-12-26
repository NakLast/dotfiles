# Press Tab to pick from a vertical fzf list:
#   after `cd `                      -> folders
#   after the commands listed below  -> files and folders
# Everywhere else, Tab completes as usual.
# In the list: Tab moves down, Shift+Tab goes to the parent folder, and Enter
# opens a folder or chooses the item. "./" chooses the folder you are in.

status is-interactive; or exit
type -q fzf; or exit

# Commands that get the file list. Add or remove names here.
set -g fzf_tab_file_commands source nvim vim nano cat bat less head tail ls eza cp mv rm

function __fzf_tab_entries --argument-names mode --description 'folders (with a /) first, then files'
    set -l entries $argv[2..]
    set -q entries[1]; or return
    set -l dirs (path filter --type=dir -- $entries)
    set -q dirs[1]; and printf '%s/\n' $dirs
    test $mode = files; and path filter --invert --type=dir -- $entries
end

function __fzf_tab_names --argument-names mode root query --description 'names to list in one folder'
    # Hidden names are listed after the normal ones. A search that starts with
    # a dot lists only hidden names.
    set -l visible "$root"*
    set -l hidden "$root".*
    if string match -q '.*' -- "$query"
        set visible
    end
    set -l entries (__fzf_tab_entries $mode $visible) (__fzf_tab_entries $mode $hidden)
    set -q entries[1]; and string sub -s (math (string length -- "$root") + 1) -- $entries
end

function __fzf_tab_parent --argument-names base --description 'the folder above a typed path'
    switch "$base"
        case '' './'
            echo ../
        case '~/'
            string replace -r '[^/]+$' '' -- $HOME
        case /
            echo /
        case '*'
            if string match -qr '(^|/)\.\./$' -- $base
                echo $base../
            else
                string replace -r '[^/]+/+$' '' -- $base
            end
    end
end

function __fzf_tab --description 'fzf picker for cd and file commands, normal completion otherwise'
    set -l words (commandline -xpc) # finished words before the cursor
    set -l token (commandline -ct)  # word under the cursor

    set -l mode
    if test (count $words) -eq 1; and test "$words[1]" = cd
        set mode folders
    else if contains -- "$words[1]" $fzf_tab_file_commands
        set mode files
    end

    # Options, variables, quotes and wildcards are left to fish.
    if test -z "$mode"; or string match -qr '^-|[$"\'*?{(]' -- "$token"
        commandline -f complete
        return
    end

    set token (string unescape -- "$token")
    # `..` and `~` on their own mean "look inside that folder".
    if string match -qr '(^|/)\.\.$|^~$' -- "$token"
        set token "$token/"
    end

    # Split "path/to/par" into the folder to list and the text to search for.
    set -l base (string match -r '^.*/' -- "$token"); or set base ''
    set -l query (string replace -r '^.*/' '' -- "$token")
    set -l root (string replace -r '^~/' "$HOME/" -- "$base")
    if test -n "$base"; and not test -d "$root"
        commandline -f complete
        return
    end

    # The preview shows what is inside the highlighted folder or file.
    set -l list 'ls -1A'
    type -q eza; and set list 'eza --oneline -a --group-directories-first --icons=always --color=always'
    set -l show 'head -n 200'
    type -q bat; and set show 'bat --color=always --style=plain --line-range=:200'
    set -l item '"$FZF_TAB_ROOT"{}'
    set -l preview "test -d $item && $list -- $item; test -f $item && $show -- $item"

    # Shift+Tab and Enter close fzf, and the loop opens it again in the new folder.
    set -lx FZF_TAB_ROOT
    set -l choice
    while true
        set FZF_TAB_ROOT (string replace -r '^~/' "$HOME/" -- "$base")
        set -l names (__fzf_tab_names $mode "$FZF_TAB_ROOT" "$query")
        test -n "$base"; and test -z "$query"; and set -p names ./

        set -l opts --reverse --read0 --print0 --expect=shift-tab,enter --bind=tab:down --cycle \
            --query="$query" --prompt="$words[1] $base" --preview=$preview \
            --header='Tab next   Shift+Tab back   Enter open/choose'
        # A typed name with a single match is completed without opening the list.
        test -n "$query"; and set -a opts --select-1

        set -l result (string join0 -- $names | fzf $opts | string split0)
        set choice $result[2]

        switch "$result[1]"
            case shift-tab
                set base (__fzf_tab_parent "$base")
                set query ''
            case enter
                # Open a folder that has something to list. Choose anything else.
                if test "$choice" != ./; and string match -q '*/' -- "$choice"
                    set -l inside (__fzf_tab_names $mode (string replace -r '^~/' "$HOME/" -- "$base$choice") '')
                    if set -q inside[1]
                        set base "$base$choice"
                        set query ''
                        continue
                    end
                end
                break
            case '*'
                break
        end
    end

    if test -n "$choice"
        set -l picked "$base$choice"
        test "$choice" = ./; and set picked "$base"
        set -l prefix ''
        if string match -q '~/*' -- "$picked" # keep ~ unquoted so it still expands
            set prefix '~/'
            set picked (string sub -s 3 -- "$picked")
        end
        commandline -rt -- "$prefix"(string escape -- "$picked")
        # A file is a finished word, so add a space. A folder can be Tabbed into.
        string match -q '*/' -- "$choice"; or commandline -i ' '
    end
    commandline -f repaint
end

bind tab __fzf_tab
bind -M insert tab __fzf_tab
