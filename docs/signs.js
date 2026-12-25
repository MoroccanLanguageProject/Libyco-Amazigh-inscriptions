// The sign keyboard: shapes, and one table of starting values for each script. Every value can be changed on the page.
"use strict";
// ---------------- CONFIG ----------------
// Shapes, drawn in a 40 x 40 box as they stand in a VERTICAL line read from bottom to top.
// h: 1 marks a shape drawn as in a HORIZONTAL line; the page turns it when needed. still: 1 marks a shape that is never turned.
const DOT = (x, y) => `M${x - 1.6} ${y}a1.6 1.6 0 1 0 3.2 0a1.6 1.6 0 1 0-3.2 0`, RINGS = "M20 8a12 12 0 1 0 .01 0z";
const SIGNS = [
  { id: "stroke", name: "One stroke across the line", draw: "M8 20h24" },
  { id: "strokeAlong", name: "One stroke along the line", draw: "M20 8v24" },
  { id: "pairAcross", name: "Two strokes across the line", draw: "M8 14h24M8 26h24" },
  { id: "pairAlong", name: "Two strokes along the line", draw: "M14 8v24M26 8v24" },
  { id: "threeAcross", name: "Three strokes across the line", draw: "M8 11h24M8 20h24M8 29h24" },
  { id: "threeAlong", name: "Three strokes along the line", draw: "M11 8v24M20 8v24M29 8v24" },
  { id: "fourAcross", name: "Four strokes across the line", draw: "M8 8h24M8 16h24M8 24h24M8 32h24" },
  { id: "fourAlong", name: "Four strokes along the line", draw: "M8 8v24M16 8v24M24 8v24M32 8v24" },
  { id: "cross", name: "Cross, upright or slanted", draw: "M20 8v24M8 20h24" },
  { id: "circle", name: "Circle", draw: RINGS },
  { id: "square", name: "Square", draw: "M10 10h20v20h-20z" },
  { id: "dotCircle", name: "Circle with a dot", draw: RINGS + DOT(20, 20) },
  { id: "dotSquare", name: "Square with a dot", draw: "M10 10h20v20h-20z" + DOT(20, 20) },
  { id: "barCircle", name: "Circle with a line", draw: RINGS + "M8 20h24" },
  { id: "circleAlong", name: "Circle with a line along the writing", draw: RINGS + "M20 8v24" },
  { id: "crossCircle", name: "Circle with a cross", draw: RINGS + "M8 20h24M20 8v24" },
  { id: "bracket", name: "Open square, opening along the line", draw: "M10 10v20h20v-20" },
  { id: "bracketSide", name: "Open square, opening to the right of the line", draw: "M30 10h-20v20h20" },
  { id: "bracketDown", name: "Open square, opening to the left of the line", h: 1, draw: "M10 30v-20h20v20" },
  { id: "arc", name: "Open curve", still: 1, draw: "M27 9a12 12 0 1 0 0 22" },
  { id: "angle", name: "Angle, point ahead", draw: "M9 30l11-20 11 20" },
  { id: "vee", name: "V, point behind; possibly a container or start mark", draw: "M9 10l11 20 11-20" },
  { id: "angleSide", name: "Angle, point to the left of the line", draw: "M30 9l-20 11 20 11" },
  { id: "angleRight", name: "Angle, point to the right of the line", draw: "M10 9l20 11-20 11" },
  { id: "hook", name: "Stroke with a short arm", draw: "M17 32v-24l9 8" },
  { id: "hookSide", name: "Stroke across the line with a short arm", h: 1, draw: "M17 32v-24l9 8" },
  { id: "twoHooks", name: "Two strokes with a short arm", draw: "M15 32v-24l-8 8M25 32v-24l8 8" },
  { id: "zig", name: "Zigzag of three strokes", draw: "M6 26l8-14 12 16 8-14" },
  { id: "wave", name: "Zigzag of four strokes (W)", draw: "M6 10l7 20 7-16 7 16 7-20" },
  { id: "comb", name: "Three strokes on a base", draw: "M8 10v20h24v-20M20 10v20" },
  { id: "combSide", name: "Three strokes on a base, to the right (E)", draw: "M30 8h-20v24h20M10 20h20" },
  { id: "combDown", name: "Three strokes under a bar", h: 1, draw: "M8 30v-20h24v20M20 10v20" },
  { id: "tee", name: "T", draw: "M8 10h24M20 10v22" },
  { id: "teeSide", name: "T on its side", draw: "M10 8v24M10 20h22" },
  { id: "fork", name: "Three branches", draw: "M20 32v-12l-11-11M20 20l11-11" },
  { id: "aitch", name: "H", draw: "M11 8v24M29 8v24M11 20h18" },
  { id: "aitchSide", name: "H on its side", draw: "M8 10h24M8 30h24M20 10v20" },
  { id: "hourglass", name: "X closed at both ends", still: 1, draw: "M10 8h20l-20 24h20z" },
  { id: "halfglass", name: "X closed at one end", still: 1, draw: "M10 8l20 24h-20l20-24" },
  { id: "bow", name: "X closed at the sides", still: 1, draw: "M8 10v20l24-20v20z" },
  { id: "divide", name: "Stroke between two dots", h: 1, draw: "M8 20h24" + DOT(20, 11) + DOT(20, 29) },
  { id: "spiral", name: "Square spiral", h: 1, draw: "M9 9h22v22h-22M9 23v-7h14v8h-8" },
  { id: "trident", name: "V with a middle stroke", draw: "M8 12l12 18 12-18M20 10v19" },
  { id: "twoCross", name: "Two strokes crossed by one", draw: "M6 20h28M15 9v22M25 9v22" },
  { id: "threeCross", name: "Three strokes crossed by one", draw: "M4 20h32M12 9v22M20 9v22M28 9v22" },
  { id: "grid", name: "Two strokes crossed by two (#)", draw: "M15 7v26M25 7v26M7 15h26M7 25h26" },
  { id: "backTees", name: "Two T back to back", draw: "M5 20h11M16 9v22M24 9v22M24 20h11" },
  { id: "backBrackets", name: "Two open squares back to back", draw: "M7 9h9v22h-9M33 9h-9v22h9" },
  { id: "arcStroke", name: "Curve against a stroke", draw: "M27 7v26M27 14h-7a6 6 0 0 0 0 12h7" },
  { id: "strokeTwoDots", name: "Stroke with two dots at the top", h: 1, draw: "M20 9v24" + DOT(11, 10) + DOT(29, 10) },
  { id: "strokeTwoLow", name: "Stroke with two dots at the foot", h: 1, draw: "M20 7v24" + DOT(11, 30) + DOT(29, 30) },
  { id: "strokeDot", name: "Stroke and a dot", h: 1, draw: "M20 7v17" + DOT(20, 32) },
  { id: "dot", name: "One dot", draw: DOT(20, 20) },
  { id: "dots2", name: "Two dots (:)", h: 1, draw: DOT(20, 13) + DOT(20, 27) },
  { id: "dots3", name: "Three dots, upright", h: 1, draw: DOT(20, 9) + DOT(20, 20) + DOT(20, 31) },
  { id: "dots3flat", name: "Three dots in a row", h: 1, draw: DOT(9, 20) + DOT(20, 20) + DOT(31, 20) },
  { id: "dots3tri", name: "Three dots in a triangle", h: 1, draw: DOT(13, 10) + DOT(27, 20) + DOT(13, 30) },
  { id: "dots4", name: "Four dots, upright", h: 1, draw: DOT(20, 6) + DOT(20, 15) + DOT(20, 25) + DOT(20, 34) },
  { id: "dots4sq", name: "Four dots in a square", h: 1, draw: DOT(12, 12) + DOT(28, 12) + DOT(12, 28) + DOT(28, 28) },
  { id: "dots5", name: "Five dots", h: 1, draw: DOT(11, 11) + DOT(29, 11) + DOT(20, 20) + DOT(11, 29) + DOT(29, 29) },
  { id: "eff", name: "Two open squares joined", h: 1, draw: "M7 9h9v22h-9M33 9h-9v22h9M16 20h8" },
  { id: "effUp", name: "Two open squares, one above the other", h: 1, draw: "M10 7v9h20v-9M10 33v-9h20v9" },
  { id: "arcs", name: "Two curves back to back", h: 1, draw: "M8 8c13 2 13 22 0 24M32 8c-13 2-13 22 0 24" },
  { id: "yaz", name: "Two curves on a stroke", h: 1, draw: "M20 6v28M9 7c1 14 21 14 22 0M9 33c1-14 21-14 22 0" },
  { id: "sigma", name: "Zigzag, upright", h: 1, draw: "M28 8l-16 6 16 6-16 6 16 6" },
  { id: "eight", name: "Two circles, one above the other", h: 1, draw: "M20 7a6.5 6.5 0 1 0 .01 0zM20 20a6.5 6.5 0 1 0 .01 0z" },
  { id: "curl", name: "Curve with curled ends", h: 1, draw: "M28 11a4 4 0 1 1-4-4M24 7c-18 0-18 26 0 26M28 29a4 4 0 1 0-4 4" },
  { id: "eCross", name: "Open square with a cross", h: 1, draw: "M30 8h-19v24h19M11 20h16M21 13v14" },
  { id: "triangle", name: "Triangle", draw: "M20 8l12 22h-24z" },
  { id: "crossSquare", name: "Square with a cross", draw: "M9 9h22v22h-22zM20 9v22M9 20h22" },
  { id: "barSquare", name: "Square with a line", draw: "M10 10h20v20h-20zM10 20h20" },
  // Tuareg joined letters: one sign for two consonants
  { id: "j-nt", name: "N and T joined", h: 1, draw: "M9 9h22M20 9v24" }, { id: "j-lt", name: "L and T joined", h: 1, draw: "M11 8v24M29 8v24M11 20h18M20 13v14" },
  { id: "j-mt", name: "M and T joined", h: 1, draw: "M26 14h-15v18h20M20 14h12M26 7v14" }, { id: "j-rt", name: "R and T joined", h: 1, draw: "M14 11a9 9 0 1 0 .01 0zM23 20h13M30 13v14" },
  { id: "j-st", name: "S and T joined", h: 1, draw: "M14 11a9 9 0 1 0 .01 0zM23 20h13M30 13v14" + DOT(14, 20) }, { id: "j-bt", name: "B and T joined", h: 1, draw: "M14 11a9 9 0 1 0 .01 0zM5 20h31M30 13v14" },
  { id: "j-nk", name: "N and K joined", h: 1, draw: "M20 13v14" + DOT(15, 8) + DOT(20, 3) + DOT(25, 8) + DOT(15, 32) + DOT(20, 37) + DOT(25, 32) }, { id: "j-nd", name: "N and D joined", h: 1, draw: "M8 9v22h24v-22M20 9v22" },
  { id: "j-ng", name: "N and G joined", h: 1, draw: "M20 7v26" + DOT(11, 9) + DOT(29, 9) + DOT(11, 31) + DOT(29, 31) }, { id: "j-ns", name: "N and S joined", h: 1, draw: RINGS + "M16 13v14" + DOT(24, 20) },
  { id: "j-nz", name: "N and Z joined", h: 1, draw: "M20 7v26M9 32l11-14 11 14" }, { id: "j-wt", name: "W and T joined", h: 1, draw: "M22 7v26M11 20h23" + DOT(12, 12) + DOT(12, 28) }
];
// Values: [consonant, weight]; "" means that the sign is not read; no value means that you must assign one.
const TABLES = [
  // Values after J.-B. Chabot's collection (RIL, 1940) as listed by Mnamon, Scuola Normale Superiore; ç is written ṣ, ṡ is written c (sh) or s.
  // One stroke: N across the line at Dougga and in Morocco, along the line on many eastern stones (W. Pichler 2007). Angle and square: see the paper.
  { id: "old", name: "Libyco-Amazigh", hint: "Ancient signs with the values of the published tables. They differ between east and west, and western values are less sure.", keys: {
    stroke: [["n", 1]], strokeAlong: [["z", .6], ["n", .4]], pairAcross: [["l", .8], ["w", .1], ["n", .1]], pairAlong: [["w", .8], ["l", .1], ["n", .1]], cross: [["t", 1]], circle: [["r", 1]], square: [["r", .7], ["b", .2], ["m", .1]], dotCircle: [["b", .9], ["s", .1]],
    bracket: [["m", 1]], bracketSide: [["d", 1]], bracketDown: [["d", 1]], angle: [["d", 1]], vee: [["", .8], ["d", .2]], hook: [["g", 1]], twoHooks: [["k", 1]], zig: [["y", 1]], threeAcross: [["h", 1]], threeAlong: [["h", 1]], fourAlong: [["ṭ", 1]], fork: [["ṭ", 1]], tee: [["ṣ", 1]], teeSide: [["ṣ", 1]],
    hourglass: [["s", 1]], arc: [["s", .6], ["m", .4]], wave: [["c", .6], ["s", .4]], comb: [["c", .6], ["s", .4]], halfglass: [["f", 1]], bow: [["f", 1]], aitch: [["ẓ", 1]], aitchSide: [["ẓ", 1]], divide: [["q", .7], ["ɣ", .3]], spiral: [["t", .5], ["h", .5]], combDown: [["z", 1]] } },
  // Values by region (Ahaggar, Ghat, Air, Azawagh, Adrar, Tawellemmet): M. Aghali-Zakara 1993 as listed by Wikipedia; shapes after the regional Noto Sans Tifinagh fonts.
  { id: "tuareg", name: "Tuareg", hint: "Traditional Tifinagh. Several letters change with the region, so they come with more than one value.", keys: {
    dot: [["", 1]], barCircle: [["b", 1]], circleAlong: [["b", 1]], angleRight: [["d", 1]], angleSide: [["d", 1]], bracketSide: [["d", 1]], bracketDown: [["d", 1]], comb: [["ḍ", .7], ["d", .3]], eff: [["f", 1]], effUp: [["f", 1]], aitch: [["f", .6], ["g", .4]], strokeTwoDots: [["g", 1]], strokeTwoLow: [["g", 1]],
    dots4: [["h", 1]], arcs: [["j", .6], ["z", .4]], dots3tri: [["k", 1]], pairAcross: [["l", 1]], bracket: [["m", 1]], stroke: [["n", 1]], dots3flat: [["q", 1]], dots3: [["ɣ", .8], ["x", .1], ["q", .1]], dots5: [["ɣ", .6], ["g", .4]], circle: [["r", 1]], dotCircle: [["s", 1]], curl: [["c", 1]], eight: [["c", 1]],
    cross: [["t", 1]], eCross: [["ṭ", 1]], dots2: [["w", 1]], dots4sq: [["x", .8], ["q", .2]], sigma: [["y", 1]], zig: [["y", 1]], yaz: [["z", .7], ["ẓ", .2], ["j", .1]], grid: [["ẓ", .4], ["z", .3], ["j", .3]], hookSide: [["ẓ", .6], ["z", .4]], threeAlong: [["ɣ", 1]], fourAcross: [["x", 1]], fourAlong: [["h", 1]], twoCross: [["n", 1]], strokeDot: [["n", 1]],
    "j-bt": [["bt", 1]], "j-lt": [["lt", 1]], "j-mt": [["mt", 1]], "j-nt": [["nt", 1]], "j-rt": [["rt", 1]], "j-st": [["st", 1]], "j-wt": [["wt", 1]], "j-nd": [["nd", 1]], "j-ng": [["ng", 1]], "j-nk": [["nk", 1]], "j-ns": [["ns", 1]], "j-nz": [["nz", 1]] } },
  // The first eleven are the signs whose value the RIL gives as unknown; the others are shapes met on rocks, given without a value.
  { id: "open", name: "Value to assign", hint: "Signs of unknown or disputed value, and other shapes. You choose the value after adding the sign.", keys: {
    barCircle: null, vee: null, trident: null, twoCross: null, grid: null, threeCross: null, backTees: null, backBrackets: null, combSide: null, arcStroke: null, strokeTwoDots: null, circleAlong: null, crossCircle: null, dotSquare: null, barSquare: null, crossSquare: null, triangle: null, angleSide: null, angleRight: null, eight: null, dot: null, dots2: null, dots3: null, dots3tri: null, dots4sq: null, dots5: null, fourAcross: null } }
];
const CONSONANTS = ["b", "c", "d", "ḍ", "f", "g", "ɣ", "h", "j", "k", "l", "m", "n", "q", "r", "s", "ṣ", "t", "ṭ", "w", "x", "y", "z", "ẓ"];
const JOINED = ["bt", "lt", "mt", "nt", "rt", "st", "wt", "nd", "ng", "nk", "ns", "nz"];
const SOUND = { c: "sh", "ɣ": "gh", x: "kh", j: "zh", q: "q, deep k" };
const EXAMPLE = { name: "Tazzarine", lines: [["vee", "cross", "stroke", "cross", "angle", "circle", "pairAcross"], ["vee", "stroke", "cross", "pairAlong", "circle", "stroke", "square"]],
  image: "example-drawing.png", // our own drawing, not the published figure
  boxes: [[[0.1588,0.821,0.1187,0.117],[0.1613,0.703,0.1187,0.099],[0.1487,0.64,0.1288,0.014],[0.1338,0.492,0.1388,0.106],[0.1713,0.338,0.1125,0.113],[0.2437,0.224,0.1075,0.087],[0.31,0.127,0.12,0.087]],[[0.475,0.778,0.1363,0.139],[0.5088,0.685,0.115,0.032],[0.5225,0.548,0.1237,0.098],[0.57,0.406,0.1,0.109],[0.6288,0.295,0.1,0.079],[0.6963,0.242,0.0775,0.049],[0.7312,0.137,0.125,0.1]]] };
// ----------------------------------------
