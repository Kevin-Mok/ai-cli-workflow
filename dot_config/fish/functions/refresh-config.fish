function refresh-config
    # Settle repo/live drift with bmoi, then regenerate and source shortcuts.
    set -l why ''
    if test "$argv[1]" = --chezmoi
        set why 'Using the chezmoi refresh path (--chezmoi)'
        set -e argv[1]
    else if not command -sq bmoi
        set why 'bmoi is not on PATH; using the chezmoi refresh path'
    end
    if test -n "$why"
        # That path ignores arguments, so --dry-run would write for real.
        if test (count $argv) -gt 0
            cli-message ❌ "The chezmoi refresh path takes no arguments: $argv. Run build-bmoi first" >&2
            return 2
        end
        cli-message 🔄 "$why" >&2
        refresh-config-chezmoi
        return $status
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
    # The old chezmoi run_after hook did this after every real apply. link-claude-skills
    # costs ~0.7 s, so now it runs only when a skill is newer than its stamp.
    set -l link_skills "$HOME/scripts/link-claude-skills"
    set -l link_stamp "$HOME/.local/state/bmoi/link-claude-skills.stamp"
    set -l skills_root "$HOME/.agents/skills"
    set -l skills_newer 0
    if test ! -e "$link_stamp"
        set skills_newer 1
    else if test -d "$skills_root"
        set -l candidate (find "$skills_root" -newer "$link_stamp" -print -quit 2>/dev/null | string collect)
        if test -n "$candidate"
            set skills_newer 1
        end
    end
    if test $skills_newer -eq 1
        if test -x "$link_skills"
            cli-message 🔄 '[start] link claude skills' >&2
            "$link_skills"
            or return $status
            mkdir -p (dirname "$link_stamp")
            touch "$link_stamp"
        else
            cli-message ⚠️ "link-claude-skills not found at $link_skills" >&2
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
