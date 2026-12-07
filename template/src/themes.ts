// Brand themes for Altmed Medical Center shorts. Pick one per video in the job file ("theme").
export type Theme = {
  accent: string;      // highlight colour (headline line 2, badges, caption boxes)
  accentInk: string;   // text colour on top of the accent
  bgTop: string;
  bgBottom: string;
  headFont: string;
  headWeight: number;
  headUpper: boolean;
  headSize: number;
  capUpper: boolean;
  dash: boolean;       // moving dashed side lines (road feel)
};

export const THEMES: Record<string, Theme> = {
  // Navy + gold: DOT drivers (matches the DOT physical sample)
  dot: { accent: "#fec330", accentInk: "#141a22", bgTop: "#141d2b", bgBottom: "#0b1118", headFont: "Anton", headWeight: 400, headUpper: true, headSize: 128, capUpper: true, dash: true },
  // Navy-blue + teal: patients / everyday health (matches the lab-test sample)
  teal: { accent: "#2ec4b0", accentInk: "#0d2233", bgTop: "#17344f", bgBottom: "#0c1e31", headFont: "Montserrat", headWeight: 900, headUpper: false, headSize: 96, capUpper: false, dash: false },
  // Charcoal + amber: employers / workplace
  charcoal: { accent: "#f2a93b", accentInk: "#1b1d21", bgTop: "#25282d", bgBottom: "#141619", headFont: "Anton", headWeight: 400, headUpper: true, headSize: 124, capUpper: true, dash: false },
  // Deep plum + coral: weight and metabolic health
  plum: { accent: "#ff8a6b", accentInk: "#2a1427", bgTop: "#2e1c37", bgBottom: "#1a1020", headFont: "Montserrat", headWeight: 900, headUpper: false, headSize: 96, capUpper: false, dash: false },
};
