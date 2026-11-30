set -g fish_greeting

set -gx HOMEBREW_NO_ENV_HINTS 1
set -q CODEARTIFACT_AUTH_TOKEN; or set -gx CODEARTIFACT_AUTH_TOKEN ''

eval (/opt/homebrew/bin/brew shellenv)

if status is-interactive
    bind super-s forward-char
    bind ctrl-s forward-char
    bind alt-s nextd-or-forward-word
    bind super-r history-pager
    bind super-z undo
    fnm env --use-on-cd --shell fish | source

    if test -n "$fish_private_mode"
        set -gx STARSHIP_PRIVATE_MODE 1
    else
        set -e STARSHIP_PRIVATE_MODE
    end

    starship init fish | source
end
