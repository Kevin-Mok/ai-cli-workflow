function opencode --description 'Route free/paid DeepSeek Flash with ai-pace, then run OpenCode'
    # Free Flash while its pool is open; paid OpenCode Go Flash once it is exhausted.
    if command -q ai-pace
        ai-pace --route-opencode
    end
    command opencode $argv
end
