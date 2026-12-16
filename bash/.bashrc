# If not running interactively, don't do anything
[[ $- != *i* ]] && return

# --- OS-SPECIFIC ---
case "$(uname -s)" in
    Darwin)
        export GOPATH="$HOME/go"

        # macOS ships BSD ls (no --color=auto); use GNU coreutils' gls if installed
        if command -v gls >/dev/null 2>&1; then
            alias ls='gls --color=auto'
            alias ll='gls -la --color=auto'
        else
            alias ls='ls -G'
            alias ll='ls -laG'
        fi

        alias update='brew update && brew upgrade'

        # Added by OrbStack: command-line tools and integration
        # This won't be added again if you remove it.
        source ~/.orbstack/shell/init.bash 2>/dev/null || :
        ;;
    Linux)
        export GOPATH='/opt/go-workspace'
        export LIBVIRT_DEFAULT_URI="qemu:///system"
        export __NV_DISABLE_EXPLICIT_SYNC=1

        alias ll='ls -la --color=auto'
        alias ls='ls --color=auto'
        if command -v pacman >/dev/null 2>&1; then
            alias update='sudo pacman -Syu'
        elif command -v apt-get >/dev/null 2>&1; then
            alias update='sudo apt update && sudo apt upgrade'
        fi
        alias virst=virsh
        alias hyperctl='hyprctl'
        alias lg='looking-glass-client -F'
        # Wayland fix for VS Code
        alias code='code --enable-features=UseOzonePlatform --ozone-platform=wayland'
        ;;
esac

# --- EXPORTS & PATHS ---
# fish can't source this file; fish/config.fish repeats these values, keep them in sync.
export PATH="$HOME/.local/bin:$HOME/.local/npm/bin:$HOME/.cargo/bin:$HOME/.tfenv/bin:$GOPATH/bin:$PATH"
export EDITOR='nvim'
export VISUAL='nvim'
export PAGER='less'
export LESS='-RF --mouse'
# difft is git's diff.external, and it can spend minutes on one file (a 530KB
# generated docs.go took >60s). Past this size it uses a line-oriented diff,
# which is what stops `git diff` appearing to hang when the pager asks for more.
export DFT_BYTE_LIMIT=500000
export KUBECONFIG="$HOME/.kube/config"

# --- ALIASES ---
# fish sources only the top-level `alias` lines of this file, so shared aliases
# must stay one-line `alias name='...'` definitions.
# fish mirrors this guarded wrapper in config.fish; a function, unlike an alias, also applies after CLAUDE_CONFIG_DIR=
command -v claude-wrap >/dev/null && claude() { claude-wrap "$@"; }
alias c2='CLAUDE_CONFIG_DIR="$HOME/.claude2" claude'
alias claude2='CLAUDE_CONFIG_DIR="$HOME/.claude2" claude'
alias cc2='CLAUDE_CONFIG_DIR="$HOME/.claude2" claude --continue'
alias c2='CLAUDE_CONFIG_DIR="$HOME/.claude2" claude'
alias c3='CLAUDE_CONFIG_DIR="$HOME/.claude3" claude'
alias cr2='CLAUDE_CONFIG_DIR="$HOME/.claude2" claude --resume'
alias c='claude'
alias cr='claude --resume'
alias cc='claude --continue'
which docker-compose && alias docker-compose='docker compose'
alias dc='docker compose'
alias d='docker'
alias diffthing='diffthing --llm codex --offline'
alias g='git'
alias zsm='zmx-session-manager'
alias k='kubectl'
alias ks='kubectl'
alias tf='terraform'
alias grep='grep --color=auto'
alias sudp='sudo'
alias bc='bc -q'

# git-show does not honor diff.external unless --ext-diff is passed.
git() {
    if [ "$1" = show ]; then
        shift
        command git show --ext-diff "$@"
    else
        command git "$@"
    fi
}

# Navigation & Safety
alias ..='cd ..'
alias ...='cd ../..'
alias cp='cp -iv'
alias mv='mv -iv'
alias rm='rm -vI'

# --- GIT PROMPT ---
# Provides __git_ps1. Vendored from git's contrib/completion/git-prompt.sh.
source "$HOME/.config/bash/git-prompt.sh"

# --- CUSTOM FUNCTIONS ---
mkcd() {
    mkdir -p "$1" && cd "$1"
}

nv() {
    command nvim "${@:-.}"
}

# --- KEYBINDS ---
# Readline would otherwise rebind ^W to the tty's werase and ignore the bind -x below
bind 'set bind-tty-special-chars off'

# ^W: delete only trailing whitespace if there is any, else a word like backward-kill-word
_backward_kill_space_then_word() {
    local left=${READLINE_LINE:0:READLINE_POINT}
    local right=${READLINE_LINE:READLINE_POINT}
    if [[ $left =~ [[:space:]]+$ ]]; then
        left=${left%"${BASH_REMATCH[0]}"}
    elif [[ $left =~ [[:alnum:]]*[^[:alnum:]]*$ ]]; then
        left=${left%"${BASH_REMATCH[0]}"}
    fi
    READLINE_LINE=$left$right
    READLINE_POINT=${#left}
}
bind -x '"\C-w": _backward_kill_space_then_word'

# alt+backspace: delete one run of whitespace, letters/digits or punctuation
_backward_kill_run() {
    local left=${READLINE_LINE:0:READLINE_POINT}
    local right=${READLINE_LINE:READLINE_POINT}
    local re='([[:space:]]+|[[:alnum:]]+|[^[:alnum:][:space:]]+)$'
    [[ $left =~ $re ]] || return
    left=${left%"${BASH_REMATCH[0]}"}
    READLINE_LINE=$left$right
    READLINE_POINT=${#left}
}
bind -x '"\e\C-?": _backward_kill_run'

# alt+right: stop at word and punctuation boundaries, skipping only whitespace
_forward_word_stop_at_punct() {
    local re='^([[:alnum:]]+|[^[:alnum:][:space:]]+)?[[:space:]]*'
    [[ ${READLINE_LINE:READLINE_POINT} =~ $re ]] && (( READLINE_POINT += ${#BASH_REMATCH[0]} ))
}
bind -x '"\ef": _forward_word_stop_at_punct'

# --- BASH SETTINGS ---
shopt -s histappend
shopt -s checkwinsize
HISTSIZE=1000
HISTFILESIZE=2000

# --- THE PROMPT ---
build_prompt() {
    local EXIT="$?"

    # Color Palette (Pink/Purple/Dark Red)
    local C_FRAME="\[\e[38;5;125m\]"   # Purple frame
    local C_BRACKET="\[\e[38;5;125m\]" # Match frame
    local C_USER="\[\e[38;5;219m\]"    # Soft pink
    local C_AT="\[\e[38;5;125m\]"      # Match frame
    local C_HOST="\[\e[38;5;225m\]"    # Pale pink
    local C_DIR="\[\e[38;5;219m\]"     # Soft pink
    local C_GIT="\[\e[38;5;120m\]"     # Mint green
    local C_ERR="\[\e[38;5;196m\]"     # Bright red error
    local C_SYMBOL="\[\e[38;5;219m\]"  # Soft pink $
    local RESET="\[\e[m\]"

    local ERR_DISPLAY=""
    if [ "$EXIT" -ne 0 ]; then
        ERR_DISPLAY=" ${C_ERR}${EXIT}${RESET}"
    fi

    local LINE_1="${C_FRAME}┌──${C_BRACKET}[${C_USER}\u${C_AT}@${C_HOST}\h ${C_DIR}\W${C_BRACKET}] ${C_GIT}\$(__git_ps1 '(%s)')${RESET}${ERR_DISPLAY}"
    local LINE_2="${C_FRAME}└─${C_SYMBOL}\$${RESET} "

    local MARK_A=""
    [[ -n $TMUX ]] && MARK_A='\[\e]133;A\e\\\]'

    export PS1="${MARK_A}${LINE_1}\n${LINE_2}"
}

# A TUI that dies with a dropped ssh or zmx session leaves mouse tracking and kitty's
# keyboard protocol on. Mouse moves and keys then reach bash as escape codes it doesn't
# know, so it prints "M35;57;52M..." and rings the bell. Popping 99 keyboard levels
# empties kitty's stack, which resets the flags however many levels the TUI pushed.
# Also reset clipboard paste-event mode (5522), which claude-wrap enables. If a
# wrapper is interrupted before cleanup, subsequent apps otherwise receive OSC
# clipboard packets instead of ordinary pasted text.
INPUT_MODES_OFF='\e[?1000l\e[?1002l\e[?1003l\e[?1006l\e[<99u\e[?5522l'

PROMPT_COMMAND='build_prompt; printf "$INPUT_MODES_OFF"'

# Inside tmux, mark each prompt (OSC 133;A, added by build_prompt) and the start
# of each command's output (OSC 133;C). tmux's copy mode jumps between them, and
# kitmux's cmd+shift+c uses that to copy the last command's output. Plain kitty
# tabs get these marks from kitty's own shell integration, so this stays tmux-only.
[[ -n $TMUX ]] && PS0='\e]133;C\e\\'

# --- TOOLS ---
# FZF keybindings + completion (installed via: brew install fzf or pacman -S fzf)
if command -v fzf >/dev/null 2>&1; then
    eval "$(fzf --bash)"
fi
source ~/.local/share/zitty/current/zitty-bashrc.bash


# Added by Antigravity CLI installer
export PATH="$HOME/.local/bin:$PATH"

export ANDROID_HOME="$HOME/Android/Sdk"
export PATH="$PATH:$ANDROID_HOME/cmdline-tools/latest/bin"
