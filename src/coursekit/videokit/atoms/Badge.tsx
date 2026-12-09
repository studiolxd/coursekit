import React from "react";
import { useColor, useShapes, useText, useTheme } from "../theme";

// A number (or a short mark) on a fill of the theme: the order of a step or of an item of a list. A circle, unless the style
// sets a radius (config/video.yaml › shapes): then a square with that rounding, as a brand with square corners marks its steps.
// Its fill and its ink are those of config/video.yaml › badge (the accent and the ink on it, by default): a role of the theme
// or a hex of the brand; with no ink, the one that reads on the fill.

const luminance = (hex: string) => {
  const m = /^#?([0-9a-f]{6})$/i.exec(hex.trim());
  if (!m) return null;
  const channel = (i: number) => {
    const c = parseInt(m[1].slice(i, i + 2), 16) / 255;
    return c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4);
  };
  return 0.2126 * channel(0) + 0.7152 * channel(2) + 0.0722 * channel(4);
};

const contrast = (a: string, b: string) => {
  const la = luminance(a), lb = luminance(b);
  return la === null || lb === null ? 0 : (Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05);
};

export const Badge: React.FC<{ children: React.ReactNode; size?: number; tone?: string }> = ({ children, size = 72, tone }) => {
  const { tokens, style } = useTheme();
  const color = useColor();
  const typeOf = useText();
  const shapes = useShapes();
  const asked = tone ?? style?.badge?.fill ?? "accent";
  const paint = (name: string) => (name.startsWith("#") ? name : color(name, "accent"));
  const fill = paint(asked);
  const own = style?.badge?.ink;
  const reads = [color("background"), color("text")].sort((a, b) => contrast(b, fill) - contrast(a, fill))[0];
  const ink = own ? paint(own) : !asked.startsWith("#") && tokens.color[`on-${asked}`] ? color(`on-${asked}`, "background") : reads;
  const { tone: _ink, ...type } = typeOf("step", { family: tokens.font.headings ?? tokens.font.family, size: size * 0.45, weight: 800,
    tone: "on-accent", leading: 1, tracking: 0 });
  return (
    <div style={{ width: size, height: size, borderRadius: shapes.corner(size / 2), background: fill, color: ink,
      display: "flex", alignItems: "center", justifyContent: "center", ...type, flex: "none" }}>{children}</div>
  );
};
