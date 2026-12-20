import { describe, expect, it } from "bun:test";
import type { GithubPreview } from "../github-preview.ts";
import { applyBrowserScroll } from "./browser-scroll.ts";

describe("applyBrowserScroll", () => {
   it("moves the nvim cursor to the requested line and suppresses cursor sync", async () => {
      const calls: { fn: string; args: unknown[] }[] = [];
      const app = {
         root: "/r/",
         currentPath: "a.md",
         nvim: {
            call: (fn: string, args: unknown[]) => {
               calls.push({ fn, args });
               return Promise.resolve();
            },
         },
         suppressCursorUntil: 0,
      };

      await applyBrowserScroll(app as unknown as GithubPreview, 7);

      expect(calls.length).toBe(1);
      expect(calls[0]?.fn).toBe("nvim_exec_lua");
      expect(typeof calls[0]?.args[0]).toBe("string");
      expect(calls[0]?.args[1]).toEqual(["/r/a.md", 7]);
      expect(app.suppressCursorUntil).toBeGreaterThan(Date.now());
   });
});
