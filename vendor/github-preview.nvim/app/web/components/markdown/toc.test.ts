import { describe, expect, it } from "bun:test";
import { pickActiveHeading } from "./toc.ts";

describe("pickActiveHeading", () => {
   const items = [
      { id: "intro", top: 0 },
      { id: "setup", top: 200 },
      { id: "usage", top: 500 },
   ];

   it("returns null when there are no headings", () => {
      expect(pickActiveHeading([], 50)).toBeNull();
   });

   it("returns the first heading when scrolled above it", () => {
      expect(pickActiveHeading(items, -10)).toBe("intro");
   });

   it("returns the last heading at or above the scroll position", () => {
      expect(pickActiveHeading(items, 0)).toBe("intro");
      expect(pickActiveHeading(items, 199)).toBe("intro");
      expect(pickActiveHeading(items, 200)).toBe("setup");
      expect(pickActiveHeading(items, 499)).toBe("setup");
      expect(pickActiveHeading(items, 500)).toBe("usage");
   });

   it("returns the last heading when scrolled past all headings", () => {
      expect(pickActiveHeading(items, 9999)).toBe("usage");
   });
});
