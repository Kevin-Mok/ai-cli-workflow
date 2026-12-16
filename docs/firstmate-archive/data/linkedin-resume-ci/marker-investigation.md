# Exact marker investigation

The suspected missing markers are an image-view artifact, not missing PDF/PNG pixels. The production Python PNG, separately rasterized canonical-context PDF, minimal Chrome flags counterfactual, no-CSP counterfactual and wrapper counterfactual all SHA256 to b8eedc253220792ee5f9d5f6492b17069ff2b61b14bfbe1707d336460ae36f80. Pillow decoded full-page RGB diff bounding box is None; no pixel differs.

All eleven bullet centers at x53..61 (1400px PNG) contain43–48 nonwhite pixels in rows273,331,453,513,570,700,760,817,907,964,1021 (9px tall windows). The exact first two previously suspected missing markers contain45 and48 pixels. HTML has the corresponding li nodes; no source change is warranted. Word-box-only evidence was insufficient; actual full raster byte identity and marker-region pixels settle it.

Evidence: python-canonical.png, marker-{minimal,no-csp,wrapper}.{html,pdf,png}, python-trace.xml (read-only mutool diagnostics). All original evidence preserved. Add in-suite raster marker checks and an invisible-marker negative to prevent future genuine glyph omissions without changing the production renderer or canonical assets.
