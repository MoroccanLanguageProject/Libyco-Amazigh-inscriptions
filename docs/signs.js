// The sign keyboard. Values are starting points: [consonant, weight]; "" means the sign is not read.
"use strict";
// ---------------- CONFIG ----------------
const SIGNS = [
  { id: "stroke", name: "One stroke", values: [["n", 1]], draw: "M8 20h24" },
  { id: "pairAcross", name: "Two strokes across the line", values: [["l", .8], ["w", .1], ["n", .1]], draw: "M8 14h24M8 26h24" },
  { id: "pairAlong", name: "Two strokes along the line", values: [["w", .8], ["l", .1], ["n", .1]], draw: "M14 8v24M26 8v24" },
  { id: "cross", name: "Cross", values: [["t", 1]], draw: "M20 8v24M8 20h24" },
  { id: "circle", name: "Circle", values: [["r", 1]], draw: "M20 9a11 11 0 1 0 .01 0z" },
  { id: "square", name: "Square", values: [["r", .7], ["b", .2], ["m", .1]], draw: "M10 10h20v20h-20z" },
  { id: "angle", name: "Angle, point first or last", values: [["d", 1]], draw: "M9 30l11-20 11 20" },
  { id: "vee", name: "V, possibly a container or start mark", values: [["", .8], ["d", .2]], draw: "M9 10l11 20 11-20" },
  { id: "dotCircle", name: "Circle with a dot", values: [["s", 1]], draw: "M20 9a11 11 0 1 0 .01 0zM20 19.5v1" },
  { id: "barCircle", name: "Circle with a line", values: [["b", 1]], draw: "M20 9a11 11 0 1 0 .01 0zM9 20h22" },
  { id: "bracket", name: "Open square", values: [["m", 1]], draw: "M10 10h20v20h-20" }
];
const CONSONANTS = ["b", "c", "d", "ḍ", "f", "g", "ɣ", "h", "j", "k", "l", "m", "n", "q", "r", "s", "ṣ", "t", "ṭ", "w", "x", "y", "z", "ẓ"];
const SOUND = { c: "sh", "ɣ": "gh", x: "kh", j: "zh", q: "q, deep k" };
const EXAMPLE = { name: "Tazzarine", lines: [["vee", "cross", "stroke", "cross", "angle", "circle", "pairAcross"], ["vee", "stroke", "cross", "pairAlong", "circle", "stroke", "square"]] };
// ----------------------------------------
