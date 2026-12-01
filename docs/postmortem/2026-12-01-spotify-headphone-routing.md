# Spotify headphone routing after restart

The rear jack played a directed test clip, but the motherboard profile had been off and ordinary playback had moved to Spotify Cable. Searching postmortem memory for headphone analog output and PipeWire desktop access identified the sink-mute incident. The unmuted sink and missing analog output distinguished this case.

Enabling the saved Pro Audio profile made the motherboard available. Manual monitoring worked only for the session. A Pulse restart also returned desktop Spotify to the hardware sink. Explicit capture and playback targets now reconnect both jack pairs. A WirePlumber 0.4 rule restores the Spotify target when either node appears.

Applying an individual WirePlumber file initially failed because its destination parent was missing. Applying the managed directory installed both files. During the first standalone WirePlumber restart the already-open paused stream lost its links. A fresh playback stream routed correctly and reconnecting the open stream restored it. Subsequent Pulse restarts restored the real Spotify stream automatically. A probe used an unsupported raw option, so verification used the real stream and graph instead.

The live graph check passed after the final restart. The user confirmed the rear jack with a directed clip before deployment. Listening at both jacks and checking Discord from a second account after login remain manual checks.
