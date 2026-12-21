import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { App } from "./app.tsx";

const root = document.getElementById("root");

if (!root) throw new Error("root element not found");

const TARGET_PAGE_ZOOM = 1.5;

function syncPageZoom() {
   // Browser zoom is per-origin and can differ by Chrome profile; cancel it so
   // the preview always renders at TARGET_PAGE_ZOOM.
   const zoom = TARGET_PAGE_ZOOM / window.devicePixelRatio;
   document.documentElement.style.setProperty("--km-zoom", String(zoom));
}

syncPageZoom();
window.addEventListener("resize", syncPageZoom);

createRoot(root).render(
   <StrictMode>
      <App />
   </StrictMode>,
);
