#!/usr/bin/env bash
# Check the running desktop after its Pulse service starts.
set -eu
links=$(pw-link -l -o)
assert_link() {
    awk -v port="$1" -v peer="$2" '
        /^[^[:space:]]/ { current=$0 }
        current == port && $1 == "|->" && $2 == peer { found=1 }
        END { exit !found }
    ' <<< "$links" || { echo "Missing link from $1 to $2" >&2; return 1; }
}
for pair in 0 2; do
    for offset in 0 1; do
        side=FL
        if (( offset )); then side=FR; fi
        channel=AUX$((pair + offset))
        assert_link "spotify_cable:monitor_$side" "spotify_monitor_capture_$pair:input_$side"
        assert_link "spotify_monitor_playback_$pair:output_$channel" "alsa_output.pci-0000_30_00.6.pro-output-0:playback_$channel"
    done
done
for side in FL FR; do
    assert_link "spotify_cable:monitor_$side" "input.spotify_virtual_mic:input_$side"
    if [[ $links == *"spotify:output_$side"* ]]; then
        assert_link "spotify:output_$side" "spotify_cable:playback_$side"
    fi
done
echo '✅ Spotify monitoring reaches both motherboard stereo pairs'
