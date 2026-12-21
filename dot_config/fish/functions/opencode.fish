function opencode --description 'Route OpenCode to OpenDesign 1214 eco with ai-pace, then run OpenCode'
    # Keep the default, small, and subagent models on OpenDesign 1214 eco.
    if command -q ai-pace
        ai-pace --route-opencode
    end
    # Heal a background service left without the OpenDesign key after login/env changes.
    if not set -q OPENCODE_AUTOFIX_DISABLE; and test -f "$HOME/.config/opencode/.env.local"
        set -l fix_cmd (command -s fix-opendesign-service 2>/dev/null)
        set -l fix_fallback $HOME/linux-config/scripts/executable_fix-opendesign-service
        if test -z "$fix_cmd"; and test -x "$fix_fallback"
            set fix_cmd $fix_fallback
        end
        if test -n "$fix_cmd"
            $fix_cmd --quiet >/dev/null 2>&1
        end
    end
    command opencode $argv
    set -l opencode_status $status

    # On Termux, push any new phone sessions to the PC so they show up locally.
    if set -q PREFIX; and string match -q '*com.termux*' $PREFIX
        if status is-interactive; and not set -q OPENCODE_SYNC_DISABLE
            set -l sync_cmd (command -v sync-opencode-sessions 2>/dev/null)
            set -l sync_fallback $HOME/linux-config/scripts/executable_sync-opencode-sessions
            if test -z "$sync_cmd"; and test -x $sync_fallback
                set sync_cmd $sync_fallback
            end
            if test -n "$sync_cmd"
                timeout 30 $sync_cmd --quiet >/dev/null 2>&1
            end
        end
    end

    return $opencode_status
end
