function spotify --description 'Restart Spotify desktop app (snap), never the browser web player'
    # Kill every running snap Spotify process so the new launch is a fresh desktop instance, not a handoff.
    pkill -f '/snap/spotify/' 2>/dev/null
    for i in (seq 50)
        pgrep -f '/snap/spotify/' >/dev/null 2>&1; or break
        sleep 0.1
    end
    nohup ~/scripts/spotify-clean $argv >/dev/null 2>&1 &
    disown
end
