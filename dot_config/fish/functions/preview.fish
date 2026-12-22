function preview --description 'Serve this web app to my phone over Tailscale'
    set -l helper ~/linux-config/dot_agents/skills/tailscale-preview/scripts/preview.py
    if not test -f $helper
        echo "preview: missing helper $helper; run refresh-config" >&2
        return 1
    end
    if not command -q python3
        echo "preview: python3 is required" >&2
        return 1
    end
    python3 $helper $argv
end
