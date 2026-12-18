# Rosé Pine Moon · interactive shell
[[ -o interactive ]] || return 0
typeset -gU path
path=("@PREFIX@/bin" "@PREFIX@/sbin" $path)
if [[ -r "$HOME/.config/zsh/mac-moon/enable-omz" && -z "${ZSH_VERSION_OMZ:-}" && -z "${ZSH_CUSTOM:-}" && -r "$HOME/.oh-my-zsh/oh-my-zsh.sh" ]]; then
  export ZSH="$HOME/.oh-my-zsh"
  ZSH_THEME=""
  plugins=(git)
  source "$ZSH/oh-my-zsh.sh"
fi
if (( ! $+functions[_zsh_autosuggest_start] )) && [[ -r "@PREFIX@/share/zsh-autosuggestions/zsh-autosuggestions.zsh" ]]; then
  ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE='fg=8'
  source "@PREFIX@/share/zsh-autosuggestions/zsh-autosuggestions.zsh"
fi
if (( $+commands[yazi] )); then
  function moon_yazi() {
    local cwd_file destination result
    cwd_file="$(mktemp -t yazi-cwd)" || return 1
    {
      command yazi "$@" --cwd-file="$cwd_file"
      result=$?
      destination="$(<"$cwd_file")"
      if [[ -n "$destination" && "$destination" != "$PWD" && -d "$destination" ]]; then
        builtin cd -- "$destination"
      fi
    } always {
      command rm -f -- "$cwd_file"
    }
    return "$result"
  }
  if (( ! $+aliases[y] && ! $+functions[y] )); then
    function y() { moon_yazi "$@"; }
  fi
fi
if [[ "$TERM" != dumb ]] && (( $+commands[starship] )) && [[ "${STARSHIP_SHELL:-}" != zsh ]]; then
  eval "$(starship init zsh)"
fi
if (( ! $+functions[_zsh_highlight] )) && [[ -r "@PREFIX@/share/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh" ]]; then
  source "@PREFIX@/share/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh"
fi
