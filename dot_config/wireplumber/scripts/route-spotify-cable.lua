-- The Pulse cable can appear after an already-playing native Spotify stream.
local objects = ObjectManager {
  Interest { type = "metadata", Constraint { "metadata.name", "=", "default" } },
  Interest { type = "node", Constraint { "node.name", "=", "spotify_cable" } },
  Interest { type = "node", Constraint { "node.name", "=", "spotify" },
             Constraint { "media.class", "=", "Stream/Output/Audio" } },
}

objects:connect("object-added", function ()
  local metadata = objects:lookup { type = "metadata" }
  local cable = objects:lookup { type = "node", Constraint { "node.name", "=", "spotify_cable" } }
  if metadata and cable then
    for stream in objects:iterate { type = "node", Constraint { "node.name", "=", "spotify" } } do
      metadata:set(stream["bound-id"], "target.node", "Spa:Id", cable["bound-id"])
    end
  end
end)
objects:activate()
