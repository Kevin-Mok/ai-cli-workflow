// @ts-nocheck
/* eslint-disable */
/* global document, getComputedStyle */
(() => {
  const root = document.querySelector("#markdown-element-id");
  if (!root) return "FAIL root not found";
  const out = [];
  const check = (label, prop, got, want) => {
    out.push(got === want ? `PASS ${label} ${prop}` : `FAIL ${prop} got ${got} want ${want}`);
  };
  const style = (el) => (el ? getComputedStyle(el) : null);
  const first = (sel) => root.matches(sel) ? root : root.querySelector(sel);
  const codeNotInPre = [...root.querySelectorAll("code")].find((c) => !c.closest("pre")) || null;

  const rootStyle = getComputedStyle(root);
  check("root", "font-size", rootStyle.fontSize, "16px");
  check("root", "line-height", rootStyle.lineHeight, "24px");
  check("root", "color", rootStyle.color, "rgb(240, 246, 252)");

  const h1 = style(first("h1"));
  check("h1", "font-size", h1?.fontSize, "32px");
  check("h1", "font-weight", h1?.fontWeight, "600");
  check("h1", "border-bottom-color", h1?.borderBottomColor, "rgba(61, 68, 77, 0.7)");

  const h2 = style(first("h2"));
  check("h2", "font-size", h2?.fontSize, "24px");
  check("h2", "margin-top", h2?.marginTop, "24px");

  const pa = style(first("p a"));
  check("p a", "color", pa?.color, "rgb(68, 147, 248)");
  check("p a", "text-decoration-line", pa?.textDecorationLine, "underline");

  const code = style(codeNotInPre);
  check("code", "background-color", code?.backgroundColor, "rgba(101, 108, 118, 0.2)");
  check("code", "font-size", code?.fontSize, "13.6px");

  const th = style(first("th"));
  check("th", "border-top-color", th?.borderTopColor, "rgb(61, 68, 77)");
  check("th", "padding-left", th?.paddingLeft, "13px");

  const tr2 = style(first("tr:nth-child(2n)"));
  check("tr:nth-child(2n)", "background-color", tr2?.backgroundColor, "rgb(21, 27, 35)");

  const pre = style(first("pre"));
  check("pre", "background-color", pre?.backgroundColor, "rgb(21, 27, 35)");
  check("pre", "padding-top", pre?.paddingTop, "16px");

  return out.join("\n");
})()
