#!/usr/bin/env bash
# =============================================================================
#  LVETTER OS — .bashrc dla użytkownika lvetter
#  Plik: distro/overlays/etc/skel/.bashrc
# =============================================================================

# Przerwij jeśli shell nieinteraktywny
[[ $- != *i* ]] && return

# ─── Kolory ──────────────────────────────────────────────────────────────────
VIOLET='\[\033[0;35m\]'
TEAL='\[\033[0;36m\]'
CYAN='\[\033[1;36m\]'
WHITE='\[\033[1;37m\]'
DIM='\[\033[0;90m\]'
RESET='\[\033[0m\]'

# ─── Prompt — piękny, dwuliniowy ─────────────────────────────────────────────
__lvetter_git_branch() {
    git branch 2>/dev/null | grep '^\*' | sed 's/\* //'
}

__lvetter_prompt() {
    local exit_code=$?
    local git_branch=$(__lvetter_git_branch)
    local git_part=""
    [[ -n "$git_branch" ]] && git_part=" ${DIM}on${RESET} ${VIOLET}${git_branch}${RESET}"
    
    local status_icon="✓"
    local status_color=$TEAL
    [[ $exit_code -ne 0 ]] && status_icon="✗ $exit_code" && status_color='\[\033[0;31m\]'
    
    # Linia 1: user@host katalog [git]
    PS1="${VIOLET}🐙 ${CYAN}\u${DIM}@${VIOLET}\h${RESET} ${TEAL}\w${RESET}${git_part}\n"
    # Linia 2: status i strzałka
    PS1+="${status_color}${status_icon}${RESET} ${VIOLET}❯${TEAL}❯${CYAN}❯${RESET} "
}

PROMPT_COMMAND=__lvetter_prompt

# ─── Aliasy ──────────────────────────────────────────────────────────────────
alias ls='ls --color=auto -h'
alias ll='ls -alF --color=auto'
alias la='ls -A --color=auto'
alias l='ls -CF'
alias grep='grep --color=auto'
alias mkdir='mkdir -pv'
alias cp='cp -iv'
alias mv='mv -iv'
alias rm='rm -i'
alias df='df -h'
alias du='du -sh'
alias free='free -h'
alias top='htop'
alias cat='bat 2>/dev/null || cat'
alias cls='clear'

# Sieć
alias myip='curl -s ifconfig.me'
alias wifilist='nmcli dev wifi list'
alias wificonnect='nmcli dev wifi connect'

# Prywatność
alias macrand='sudo macchanger -r'
alias firewall='sudo ufw status'

# Lvetter OS
alias sysinfo='fastfetch 2>/dev/null || neofetch'
alias update='sudo apt update && sudo apt upgrade -y'

# ─── Kolory dla ls ────────────────────────────────────────────────────────────
export LS_COLORS='di=1;35:ln=1;36:so=1;36:pi=1;33:ex=1;32:bd=1;35:cd=1;35:su=1;31:sg=1;31:tw=1;35:ow=1;35:'

# ─── Zmienne środowiskowe ─────────────────────────────────────────────────────
export EDITOR='mousepad'
export VISUAL='mousepad'
export TERMINAL='alacritty'
export BROWSER='firefox-esr'
export GTK_THEME='Lvetter'
export QT_STYLE_OVERRIDE='kvantum'

# ─── Historyia ────────────────────────────────────────────────────────────────
HISTSIZE=5000
HISTFILESIZE=10000
HISTCONTROL=ignoreboth:erasedups
shopt -s histappend
shopt -s checkwinsize

# ─── Autocompletion ───────────────────────────────────────────────────────────
if ! shopt -oq posix; then
    [[ -f /usr/share/bash-completion/bash_completion ]] && \
        . /usr/share/bash-completion/bash_completion
fi

# ─── Powitanie startowe ───────────────────────────────────────────────────────
__lvetter_welcome() {
    echo -e "\033[0;35m"
    echo "  🐙 Witaj w Lvetter OS v0.1.0-alpha"
    echo -e "\033[0;36m"
    echo "  Privacy.  Speed.  Elegance."
    echo -e "\033[0;90m"
    echo "  Wpisz 'fastfetch' lub 'sysinfo' dla informacji o systemie"
    echo "  Wpisz 'wifilist' aby zobaczyć sieci WiFi"
    echo -e "\033[0m"
}
__lvetter_welcome
