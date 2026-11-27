# Chrysalis — Maternal-Fetal Precision Prevention & Early Risk Screening Platform

## Production Static Web App — Netlify Instant Deployment

### Quick Deploy
Drag the `dist/` folder to [app.netlify.com/drop](https://app.netlify.com/drop) — done.

### What's Inside
- `dist/index.html` — Fully self-contained single-file app. Zero build step needed.

### Technology Stack
| Layer | Technology |
|-------|-----------|
| 3D Visualization | Three.js r128 (CDN) |
| Trend Charts | Chart.js 4.4 (CDN) |
| Fonts | Space Grotesk + Inter + JetBrains Mono (Google Fonts) |
| Risk Engine | Vanilla JS — deterministic multi-compartment model |
| Backend | None — 100% client-side, zero PHI |

### Features
- **3D Maternal-Fetal-Placental WebGL visualization** — node glow/color shifts by risk level
- **Real-time Preeclampsia & GDM risk scoring** — dual risk bars + trajectory charts
- **4 Synthetic patient profiles** — load with one click for judges' demo
- **Longitudinal trend projection** — 7-point forward trajectory across gestational weeks
- **Physician oversight panel** — mandatory review workflow with action log
- **100% local privacy** — zero external API calls, zero PHI transmitted
- **Collapsible PK-PD secondary module** — supporting clinical context

### Privacy & Safety
- All calculations execute strictly in the browser
- No server-side storage, no cookies, no analytics
- Non-diagnostic disclaimer displayed persistently
- Physician authority badge on all clinical outputs
