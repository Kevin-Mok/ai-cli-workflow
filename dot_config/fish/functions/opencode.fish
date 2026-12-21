function opencode --description 'Route free/paid DeepSeek Flash with ai-pace, then run OpenCode'
    # Free Flash while its pool is open; paid OpenCode Go Flash once it is exhausted.
    if command -q ai-pace
        ai-pace --route-opencode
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
