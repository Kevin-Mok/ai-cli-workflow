import { describe, expect, it } from "bun:test";
import { lineAtScroll, type Offsets } from "./scroll.ts";

describe("lineAtScroll", () => {
   const el = {} as HTMLElement;
   const offsets: Offsets = [
      [0, el],
      [100, el],
      [250, el],
   ];

   it("returns the largest line offset at or before y", () => {
      expect(lineAtScroll(offsets, 120)).toBe(1);
   });

   it("returns line 0 at y 0", () => {
      expect(lineAtScroll(offsets, 0)).toBe(0);
   });

   it("returns the last line past all offsets", () => {
      expect(lineAtScroll(offsets, 999)).toBe(2);
   });

   it("returns null for empty offsets", () => {
      expect(lineAtScroll([], 5)).toBe(null);
   });
});
