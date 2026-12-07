import React, { useEffect, useState } from "react";
import {
  AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, continueRender, delayRender,
  interpolate, spring, staticFile, useCurrentFrame, useVideoConfig,
} from "remotion";
import "@fontsource/anton/400.css";
import "@fontsource/montserrat/600.css";
import "@fontsource/montserrat/700.css";
import "@fontsource/montserrat/800.css";
import "@fontsource/montserrat/900.css";
import { THEMES, Theme } from "./themes";

export const FPS = 30;
const MONT = "Montserrat, sans-serif";
const PANEL = { x: 54, y: 566, w: 972, h: 830 };

type Timed = { text: string; at: number; tone?: string };
export type Scene = {
  step?: number; l1: string; l2?: string;
  vo?: { text: string; file: string; dur: number };
  seconds: number;
  image?: { file: string; credit?: string; focus?: string; video?: boolean; rate?: number; start?: number };
  graphic?: "checklist" | "quote";
  chips?: Timed[]; stamp?: Timed; big?: Timed & { sub?: string }; bubble?: Timed;
  quote?: { text: string; by?: string };
  showSource?: boolean;
};
export type Props = {
  theme: string; series: string; steps: number; source: string;
  footer: string; phone: string; disclaimer: string; music?: string;
  scenes: Scene[];
  checklist?: { title: string; items: string[] };
  end: { l1: string; l2: string; cta?: string; seconds: number; vo?: { text: string; file: string; dur: number } };
};

const sf = (s: number) => Math.round(s * FPS);
export const totalFrames = (p: Props) => p.scenes.reduce((a, s) => a + sf(s.seconds), 0) + sf(p.end.seconds);

// spring that is already "done" on the very first scene, so frame 0 shows the full hook
const usePop = (delay: number, instant = false, damping = 13) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  if (instant) return 1;
  return spring({ frame: f - delay, fps, config: { damping, stiffness: 170, mass: 0.7 } });
};

const Check: React.FC<{ color: string; size?: number }> = ({ color, size = 26 }) => (
  <svg width={size} height={size} viewBox="0 0 24 24"><path d="M5 12.5l4.2 4.2L19 7" fill="none" stroke={color} strokeWidth={3.4} strokeLinecap="round" strokeLinejoin="round" /></svg>
);

const Background: React.FC<{ t: Theme }> = ({ t }) => {
  const f = useCurrentFrame(); const off = (f * 3) % 120;
  const dash = (x: number) => (
    <div style={{ position: "absolute", left: x, top: -120 + off, width: 4, height: 2200, opacity: 0.3,
      backgroundImage: `repeating-linear-gradient(to bottom, ${t.accent} 0 46px, transparent 46px 120px)` }} />
  );
  return (
    <AbsoluteFill style={{ background: `radial-gradient(120% 70% at 50% 10%, ${t.bgTop} 0%, ${t.bgBottom} 70%)` }}>
      {t.dash && <>{dash(30)}{dash(1046)}</>}
    </AbsoluteFill>
  );
};

const TopLabel: React.FC<{ p: Props; t: Theme; step: number; progress: number }> = ({ p, t, step, progress }) => {
  if (p.steps > 0) {
    return (
      <div style={{ position: "absolute", top: 112, width: "100%", display: "flex", justifyContent: "center", alignItems: "center", gap: 10 }}>
        <div style={{ fontFamily: MONT, fontWeight: 800, fontSize: 30, letterSpacing: 4, color: t.accent, marginRight: 14 }}>{p.series.toUpperCase()}</div>
        {Array.from({ length: p.steps }, (_, i) => {
          const on = i + 1 <= step;
          return <div key={i} style={{ width: 52, height: 38, borderRadius: 9, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: MONT, fontWeight: 800, fontSize: 22,
            background: on ? t.accent : "transparent", color: on ? t.accentInk : "rgba(255,255,255,0.55)", border: on ? "none" : "2.5px solid rgba(255,255,255,0.35)" }}>{i + 1}</div>;
        })}
      </div>
    );
  }
  return (
    <div style={{ position: "absolute", top: 100, width: "100%", display: "flex", flexDirection: "column", alignItems: "center", gap: 14 }}>
      <div style={{ fontFamily: MONT, fontWeight: 800, fontSize: 28, letterSpacing: 4, color: t.accent, border: `3px solid ${t.accent}`, borderRadius: 999, padding: "8px 26px" }}>{p.series.toUpperCase()}</div>
      <div style={{ width: 200, height: 6, borderRadius: 3, background: "rgba(255,255,255,0.15)", overflow: "hidden" }}>
        <div style={{ width: `${Math.round(progress * 100)}%`, height: "100%", background: t.accent }} />
      </div>
    </div>
  );
};

const Headline: React.FC<{ t: Theme; s: Scene; instant: boolean }> = ({ t, s, instant }) => {
  const p1 = usePop(0, instant), p2 = usePop(4, instant), pb = usePop(0, instant, 9);
  const fit = (txt: string) => {
    const base = t.headSize * (s.step ? 1 : 1.05);
    const maxChars = s.step ? (t.headUpper ? 11 : 13) : (t.headUpper ? 15 : 18);
    return txt.length > maxChars ? base * maxChars / txt.length : base;
  };
  const line = (txt: string, color: string, p: number) => (
    <div style={{ fontFamily: t.headFont, fontWeight: t.headWeight, fontSize: fit(txt), lineHeight: t.headUpper ? 0.98 : 1.08, color,
      textTransform: t.headUpper ? "uppercase" : "none", letterSpacing: t.headUpper ? 0 : -1.5,
      transform: `translateY(${(1 - p) * 40}px)`, opacity: p, whiteSpace: "nowrap", textShadow: "0 6px 0 rgba(0,0,0,0.3)" }}>{txt}</div>
  );
  return (
    <div style={{ position: "absolute", top: 210, width: "100%", height: 310, display: "flex", alignItems: "center", justifyContent: "center", gap: 30, padding: "0 50px", boxSizing: "border-box" }}>
      {s.step ? (
        <div style={{ minWidth: 170, height: 170, borderRadius: 34, background: t.accent, display: "flex", alignItems: "center", justifyContent: "center",
          fontFamily: "Anton", fontSize: 126, color: t.accentInk, transform: `scale(${pb}) rotate(${(1 - pb) * -12}deg)`,
          boxShadow: "0 10px 0 rgba(0,0,0,0.35)" }}>{s.step}</div>
      ) : null}
      <div style={{ textAlign: s.step ? "left" : "center" }}>
        {line(s.l1, "#ffffff", p1)}
        {s.l2 ? line(s.l2, t.accent, p2) : null}
      </div>
    </div>
  );
};

const toneBg = (tone: string | undefined, t: Theme) =>
  tone === "accent" ? [t.accent, t.accentInk] : tone === "green" ? ["#22c58b", "#ffffff"] : tone === "red" ? ["#e5484d", "#ffffff"] : ["#ffffff", "#141a22"];

const ChipView: React.FC<{ c: Timed; t: Theme }> = ({ c, t }) => {
  const p = usePop(sf(c.at), false, 11);
  if (p <= 0.001) return null;
  const [bg, fg] = toneBg(c.tone, t);
  return (
    <div style={{ display: "inline-flex", alignItems: "center", gap: 8, background: bg, color: fg, padding: "13px 26px 13px 18px", borderRadius: 999,
      fontFamily: MONT, fontWeight: 800, fontSize: 33, transform: `scale(${p})`, boxShadow: "0 8px 22px rgba(0,0,0,0.35)" }}>
      <Check color={fg} size={30} />{c.text}
    </div>
  );
};

const Stamp: React.FC<{ s: Timed }> = ({ s }) => {
  const p = usePop(sf(s.at), false, 8);
  if (p <= 0.001) return null;
  const col = s.tone === "green" ? "#1f9e6e" : "#d93036";
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
      <div style={{ transform: `rotate(-8deg) scale(${0.6 + 0.4 * p})`, opacity: Math.min(1, p * 1.4), background: "rgba(255,255,255,0.95)", border: `10px solid ${col}`,
        borderRadius: 22, padding: "18px 40px", fontFamily: "Anton", fontSize: 104, lineHeight: 1, color: col, textAlign: "center", maxWidth: 760, boxShadow: "0 20px 50px rgba(0,0,0,0.4)" }}>
        {s.text.toUpperCase()}
      </div>
    </AbsoluteFill>
  );
};

const Big: React.FC<{ b: Timed & { sub?: string }; t: Theme }> = ({ b, t }) => {
  const p = usePop(sf(b.at), false, 12);
  if (p <= 0.001) return null;
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", background: `rgba(0,0,0,${0.35 * p})` }}>
      <div style={{ fontFamily: "Anton", fontSize: 230, color: "#fff", transform: `scale(${0.7 + 0.3 * p})`, opacity: p, textShadow: "0 10px 30px rgba(0,0,0,0.5)", lineHeight: 1 }}>
        {b.text}
      </div>
      {b.sub && <div style={{ marginTop: 18, background: t.accent, color: t.accentInk, fontFamily: MONT, fontWeight: 800, fontSize: 36, padding: "8px 24px", borderRadius: 999, opacity: p }}>{b.sub}</div>}
    </AbsoluteFill>
  );
};

const Bubble: React.FC<{ b: Timed; t: Theme }> = ({ b, t }) => {
  const f = useCurrentFrame(); const start = sf(b.at);
  const n = Math.max(0, Math.min(b.text.length, Math.floor((f - start) * 1.6)));
  if (f < start) return null;
  return (
    <div style={{ position: "absolute", left: 60, right: 60, bottom: 46, background: "#fff", borderRadius: 26, padding: "22px 30px", fontFamily: MONT, fontWeight: 800,
      fontSize: 38, color: "#141a22", textAlign: "center", boxShadow: "0 12px 30px rgba(0,0,0,0.35)" }}>
      {b.text.slice(0, n)}<span style={{ opacity: 0 }}>{b.text.slice(n)}</span>
      <div style={{ position: "absolute", bottom: -18, right: 120, width: 0, height: 0, borderLeft: "18px solid transparent", borderRight: "18px solid transparent", borderTop: "20px solid #fff" }} />
    </div>
  );
};

const Media: React.FC<{ img: NonNullable<Scene["image"]>; style?: React.CSSProperties }> = ({ img, style }) => {
  const st: React.CSSProperties = { width: "100%", height: "100%", objectFit: "cover", objectPosition: img.focus ?? "50% 40%", ...style };
  if (img.video) {
    return <OffthreadVideo src={staticFile(img.file)} muted playbackRate={img.rate ?? 1} startFrom={Math.round((img.start ?? 0) * FPS)} style={st} />;
  }
  return <Img src={staticFile(img.file)} style={st} />;
};

const Photo: React.FC<{ s: Scene; dur: number; dir: number }> = ({ s, dur, dir }) => {
  const f = useCurrentFrame();
  const moving = !!s.image?.video;
  const z = interpolate(f, [0, dur], moving ? [1.02, 1.07] : [1.06, 1.18], { extrapolateRight: "clamp" });
  const x = interpolate(f, [0, dur], [0, moving ? 0 : dir * 24], { extrapolateRight: "clamp" });
  if (!s.image) return null;
  return (
    <AbsoluteFill style={{ transform: `scale(${z}) translateX(${x}px)` }}>
      <Media img={s.image} />
    </AbsoluteFill>
  );
};

const Checklist: React.FC<{ p: Props; t: Theme; s: Scene }> = ({ p, t, s }) => {
  const pc = usePop(2, false, 13); const f = useCurrentFrame();
  const items = p.checklist?.items ?? [];
  return (
    <AbsoluteFill>
      {s.image && <Media img={s.image} style={{ filter: "blur(4px) brightness(0.75)" }} />}
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
        <div style={{ width: 830, background: "#fff", borderRadius: 30, padding: "38px 44px", transform: `translateY(${(1 - pc) * 140}px) rotate(-2deg)`, opacity: pc, boxShadow: "0 30px 60px rgba(0,0,0,0.45)" }}>
          <div style={{ fontFamily: MONT, fontWeight: 900, fontSize: 40, color: "#141a22", borderBottom: `5px solid ${t.accent}`, paddingBottom: 14, marginBottom: 16 }}>{p.checklist?.title}</div>
          {items.map((it, i) => {
            const on = f > 12 + i * 9;
            return (
              <div key={i} style={{ display: "flex", alignItems: "center", gap: 18, padding: "10px 0", fontFamily: MONT, fontWeight: 700, fontSize: items.length > 5 ? 30 : 34, color: "#1d2530" }}>
                <div style={{ minWidth: 42, height: 42, borderRadius: 10, border: on ? "none" : "3px solid #9aa6b4", background: on ? "#22c58b" : "transparent", display: "flex", alignItems: "center", justifyContent: "center" }}>{on && <Check color="#fff" size={32} />}</div>
                {it}
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
      <div style={{ position: "absolute", top: 30, right: 30, background: t.accent, color: t.accentInk, fontFamily: MONT, fontWeight: 900, fontSize: 34, padding: "10px 26px", borderRadius: 999,
        transform: `scale(${usePop(30, false, 9)})` }}>Save this</div>
    </AbsoluteFill>
  );
};

const QuoteCard: React.FC<{ s: Scene; t: Theme }> = ({ s, t }) => {
  const p = usePop(3, false, 13);
  return (
    <AbsoluteFill>
      {s.image && <Media img={s.image} style={{ filter: "blur(4px) brightness(0.6)" }} />}
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", padding: 60 }}>
        <div style={{ background: "rgba(10,18,28,0.82)", border: `3px solid ${t.accent}`, borderRadius: 28, padding: "44px 48px", opacity: p, transform: `translateY(${(1 - p) * 60}px)` }}>
          <div style={{ fontFamily: MONT, fontWeight: 800, fontSize: 46, lineHeight: 1.25, color: "#fff" }}>“{s.quote?.text}”</div>
          {s.quote?.by && <div style={{ marginTop: 22, fontFamily: MONT, fontWeight: 800, fontSize: 30, color: t.accent }}>— {s.quote.by}</div>}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Panel: React.FC<{ p: Props; t: Theme; s: Scene; idx: number; instant: boolean }> = ({ p, t, s, idx, instant }) => {
  const pp = usePop(0, instant, 16);
  const dur = sf(s.seconds);
  return (
    <div style={{ position: "absolute", left: PANEL.x, top: PANEL.y, width: PANEL.w, height: PANEL.h, borderRadius: 30, overflow: "hidden",
      border: `5px solid ${t.accent}`, boxShadow: "0 24px 50px rgba(0,0,0,0.5)", transform: `scale(${0.94 + 0.06 * pp})`, opacity: Math.min(1, pp * 1.5), background: "#0b1118" }}>
      {s.graphic === "checklist" ? <Checklist p={p} t={t} s={s} /> : s.graphic === "quote" ? <QuoteCard s={s} t={t} /> : <Photo s={s} dur={dur} dir={idx % 2 ? -1 : 1} />}
      <AbsoluteFill style={{ background: "linear-gradient(to bottom, transparent 62%, rgba(0,0,0,0.45))" }} />
      {s.big && <Big b={s.big} t={t} />}
      {s.stamp && <Stamp s={s.stamp} />}
      {s.chips && s.chips.length > 0 && (
        <div style={{ position: "absolute", left: 0, right: 0, bottom: s.bubble ? 170 : 44, display: "flex", flexWrap: "wrap", justifyContent: "center", gap: 14, padding: "0 30px" }}>
          {s.chips.map((c, i) => <ChipView key={i} c={c} t={t} />)}
        </div>
      )}
      {s.bubble && <Bubble b={s.bubble} t={t} />}
      {s.image?.credit && !s.graphic && (
        <div style={{ position: "absolute", top: 16, left: 20, fontFamily: MONT, fontWeight: 600, fontSize: 18, color: "rgba(255,255,255,0.8)", textShadow: "0 1px 3px rgba(0,0,0,0.8)" }}>{s.image.credit}</div>
      )}
    </div>
  );
};

type Word = { w: string; t: number };
const wordTimes = (text: string, dur: number): Word[] => {
  const words = text.split(/\s+/).filter(Boolean);
  const weights = words.map((w) => w.replace(/[^a-z0-9']/gi, "").length + 2 + (/[.,?!:;]$/.test(w) ? 3 : 0));
  const total = weights.reduce((a, b) => a + b, 0);
  let acc = 0;
  return words.map((w, i) => { const t = (acc / total) * dur * 0.97; acc += weights[i]; return { w, t }; });
};
const chunk = (ws: Word[]) => {
  const out: Word[][] = []; let cur: Word[] = [];
  for (const w of ws) {
    const len = cur.reduce((a, x) => a + x.w.length + 1, 0) + w.w.length;
    if (cur.length && (cur.length >= 3 || len > 19)) { out.push(cur); cur = []; }
    cur.push(w);
    if (/[.?!]$/.test(w.w)) { out.push(cur); cur = []; }
  }
  if (cur.length) out.push(cur);
  return out;
};
const Captions: React.FC<{ t: Theme; text: string; dur: number; top: number }> = ({ t, text, dur, top }) => {
  const f = useCurrentFrame(); const now = f / FPS - 0.1 - 0.05;
  const groups = chunk(wordTimes(text, dur));
  if (!groups.length) return null;
  let gi = groups.findIndex((g, i) => now >= g[0].t && (i === groups.length - 1 || now < groups[i + 1][0].t));
  if (gi < 0) gi = 0;
  const g = groups[gi];
  const p = spring({ frame: f - Math.round((g[0].t + 0.1) * FPS), fps: FPS, config: { damping: 14, stiffness: 220 } });
  return (
    <div style={{ position: "absolute", top, width: "100%", display: "flex", justifyContent: "center", gap: 12, transform: `scale(${0.9 + 0.1 * p})` }}>
      {g.map((w, i) => {
        const on = now >= w.t;
        return <div key={i} style={{ fontFamily: MONT, fontWeight: 900, fontSize: 54, textTransform: t.capUpper ? "uppercase" : "none", padding: "4px 16px", borderRadius: 10,
          background: on ? t.accent : "rgba(255,255,255,0.08)", color: on ? t.accentInk : "rgba(255,255,255,0.75)", boxShadow: on ? "0 6px 0 rgba(0,0,0,0.4)" : "none" }}>{w.w}</div>;
      })}
    </div>
  );
};

const EndCard: React.FC<{ p: Props; t: Theme }> = ({ p, t }) => {
  const p1 = usePop(0), p2 = usePop(6), p3 = usePop(14);
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", padding: "0 60px", textAlign: "center" }}>
      <div style={{ fontFamily: MONT, fontWeight: 800, fontSize: 34, letterSpacing: 4, color: "rgba(255,255,255,0.7)", opacity: p1, marginBottom: 22 }}>{p.series.toUpperCase()}</div>
      <div style={{ fontFamily: t.headFont, fontWeight: t.headWeight, fontSize: t.headUpper ? 140 : 104, color: "#fff", transform: `scale(${p1})`, lineHeight: 1.02, textTransform: t.headUpper ? "uppercase" : "none" }}>{p.end.l1}</div>
      <div style={{ fontFamily: t.headFont, fontWeight: t.headWeight, fontSize: t.headUpper ? 104 : 80, color: t.accent, transform: `translateY(${(1 - p2) * 40}px)`, opacity: p2, marginTop: 12, lineHeight: 1.05, textTransform: t.headUpper ? "uppercase" : "none" }}>{p.end.l2}</div>
      {p.end.cta && <div style={{ marginTop: 50, fontFamily: MONT, fontWeight: 800, fontSize: 40, color: t.accentInk, background: t.accent, padding: "14px 34px", borderRadius: 999, opacity: p3 }}>{p.end.cta}</div>}
      <div style={{ position: "absolute", bottom: 260, left: 0, right: 0, textAlign: "center", opacity: p3 }}>
        <div style={{ fontFamily: MONT, fontWeight: 900, fontSize: 44, color: "#fff" }}>Altmed Medical Center</div>
        <div style={{ fontFamily: MONT, fontWeight: 700, fontSize: 32, color: "rgba(255,255,255,0.85)", marginTop: 10 }}>{p.footer}</div>
        <div style={{ fontFamily: MONT, fontWeight: 800, fontSize: 36, color: t.accent, marginTop: 10 }}>{p.phone}</div>
        <div style={{ fontFamily: MONT, fontWeight: 600, fontSize: 24, color: "rgba(255,255,255,0.6)", marginTop: 16 }}>{p.disclaimer}</div>
      </div>
    </AbsoluteFill>
  );
};

const SceneView: React.FC<{ p: Props; t: Theme; s: Scene; idx: number; step: number }> = ({ p, t, s, idx, step }) => {
  const instant = idx === 0;
  return (
    <AbsoluteFill>
      <TopLabel p={p} t={t} step={step} progress={(idx + 1) / (p.scenes.length + 1)} />
      <Headline t={t} s={s} instant={instant} />
      <Panel p={p} t={t} s={s} idx={idx} instant={instant} />
      {s.vo && <Captions t={t} text={s.vo.text} dur={s.vo.dur} top={1440} />}
      {(s.showSource ?? idx > 0) && p.source && (
        <div style={{ position: "absolute", top: 1560, width: "100%", textAlign: "center", fontFamily: MONT, fontWeight: 600, fontSize: 22, color: "rgba(255,255,255,0.6)", padding: "0 60px", boxSizing: "border-box" }}>{p.source}</div>
      )}
    </AbsoluteFill>
  );
};

export const Short: React.FC<Props> = (p) => {
  const [handle] = useState(() => delayRender("fonts"));
  useEffect(() => { document.fonts.ready.then(() => continueRender(handle)); }, [handle]);
  const t = THEMES[p.theme] ?? THEMES.dot;
  const total = totalFrames(p);
  let from = 0; let lastStep = 0;
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <Background t={t} />
      {p.music && <Audio src={staticFile(p.music)} volume={(f) => interpolate(f, [0, 15, total - 30, total], [0.12, 0.12, 0.12, 0], { extrapolateRight: "clamp" })} />}
      {p.scenes.map((s, i) => {
        const len = sf(s.seconds); const start = from; from += len;
        if (s.step) lastStep = s.step;
        const step = s.graphic === "checklist" ? p.steps : lastStep;
        return (
          <Sequence key={i} from={start} durationInFrames={len}>
            <SceneView p={p} t={t} s={s} idx={i} step={step} />
            {s.vo && <Sequence from={3}><Audio src={staticFile(s.vo.file)} /></Sequence>}
          </Sequence>
        );
      })}
      <Sequence from={from} durationInFrames={sf(p.end.seconds)}>
        <EndCard p={p} t={t} />
        {p.end.vo && <Sequence from={6}><Audio src={staticFile(p.end.vo.file)} /></Sequence>}
      </Sequence>
    </AbsoluteFill>
  );
};
