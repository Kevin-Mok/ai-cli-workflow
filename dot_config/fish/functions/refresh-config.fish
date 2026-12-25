function refresh-config
    # Settle repo/live drift with bmoi, link skills when stale, then reload shortcuts.
    if not command -sq bmoi
        cli-message ❌ 'bmoi is not on PATH; run build-bmoi first' >&2
        return 2
    end
    bmoi $argv
    set -l bmoi_status $status
    if test $bmoi_status -ne 0; and test $bmoi_status -ne 3
        return $bmoi_status
    end
    for argument in $argv
        switch $argument
            case --dry-run --help -h
                return 0
        end
    end
    # The old chezmoi run_after hook did this after every real apply. The helper is silent
    # when fresh, so a refresh pays for the find but not the link run.
    set -l link_if_stale "$HOME/linux-config/scripts/executable_link-claude-skills-if-stale"
    if test -x "$HOME/scripts/link-claude-skills"
        "$link_if_stale"
        or return $status
    else
        cli-message ⚠️ "link-claude-skills not found at $HOME/scripts/link-claude-skills" >&2
    end
    set -l abbr_file $HOME/.config/fish/key_abbr.fish
    set -l shortcuts_stale 0
    for input in $HOME/aliases/key_dirs $HOME/aliases/key_files $HOME/aliases/key_aliases $HOME/scripts/sync-shortcuts
        if test -e "$input"; and test "$input" -nt "$abbr_file"
            set shortcuts_stale 1
        end
    end
    if test $shortcuts_stale -eq 1
        cli-message 🔄 '[start] sync shortcuts' >&2
        sync-shortcuts
        or begin
            set -l sync_status $status
            cli-message ❌ 'Shortcut sync failed; run sync-shortcuts to see why' >&2
            return $sync_status
        end
    end
    cli-message 🔄 '[start] source shortcuts' >&2
    source $abbr_file
    or return $status
    cli-message ✅ 'REFRESH COMPLETE'
end
