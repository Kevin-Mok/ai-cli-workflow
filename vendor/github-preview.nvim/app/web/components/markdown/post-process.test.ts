import { describe, expect, it } from "bun:test";

import { resolveImageSrc } from "./post-process.ts";

describe("resolveImageSrc", () => {
   it("prefixes html img sources with the current file directory", () => {
      expect(resolveImageSrc("../public/keepsakes/a.jpg", "docs/")).toBe(
         "/__github_preview__/image/docs/../public/keepsakes/a.jpg",
      );
      expect(resolveImageSrc("pic.png", "docs/")).toBe(
         "/__github_preview__/image/docs/pic.png",
      );
   });

   it("treats root-relative sources as repo-relative", () => {
      expect(resolveImageSrc("/public/pic.png", "docs/")).toBe(
         "/__github_preview__/image/public/pic.png",
      );
   });

   it("leaves remote, data and already-prefixed sources alone", () => {
      for (const src of [
         "https://example.com/a.png",
         "http://example.com/a.png",
         "data:image/png;base64,AAAA",
         "/__github_preview__/image/docs/a.png",
      ]) {
         expect(resolveImageSrc(src, "docs/")).toBe(src);
      }
   });

   it("keeps empty sources empty", () => {
      expect(resolveImageSrc("", "docs/")).toBe("");
   });
});
