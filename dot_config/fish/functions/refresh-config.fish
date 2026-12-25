function refresh-config
    # Settle repo/live drift with bchez, then regenerate and source shortcuts.
    set -l why ''
    if test "$argv[1]" = --chezmoi
        set why 'Using the chezmoi refresh path (--chezmoi)'
        set -e argv[1]
    else if not command -sq bchez
        set why 'bchez is not on PATH; using the chezmoi refresh path'
    end
    if test -n "$why"
        # That path ignores arguments, so --dry-run would write for real.
        if test (count $argv) -gt 0
            cli-message ❌ "The chezmoi refresh path takes no arguments: $argv. Run build-bchez first" >&2
            return 2
        end
        cli-message 🔄 "$why" >&2
        refresh-config-chezmoi
        return $status
    end
    bchez $argv
    set -l bchez_status $status
    if test $bchez_status -ne 0; and test $bchez_status -ne 3
        return $bchez_status
    end
    for argument in $argv
        switch $argument
            case --dry-run --help -h
                return 0
        end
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
