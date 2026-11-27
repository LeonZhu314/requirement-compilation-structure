import React from "react";
import { createRoot } from "react-dom/client";
import { App } from "./App";
import { syncClock } from "./lib/clock";
import "./style.css";

// The application clock (lib/clock.ts) is known before anything renders a date.
void syncClock().then(() =>
  createRoot(document.getElementById("root")!).render(<React.StrictMode><App /></React.StrictMode>));
