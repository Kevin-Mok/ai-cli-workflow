import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { App } from "./app.tsx";

const root = document.getElementById("root");

if (!root) throw new Error("root element not found");

const TARGET_PAGE_ZOOM = 2.5;

// Browser zoom is per-origin and can differ by Chrome profile; normalize only
// on load so the default matches TARGET_PAGE_ZOOM without cancelling zoom keys.
const initialZoom = TARGET_PAGE_ZOOM / window.devicePixelRatio;
document.documentElement.style.setProperty("--km-zoom", String(initialZoom));

createRoot(root).render(
   <StrictMode>
      <App />
   </StrictMode>,
);
