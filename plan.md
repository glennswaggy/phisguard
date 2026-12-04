# PhishGuard - implementation plan

## Product scope

PhishGuard is a no-login, browser-based phishing detector for pasted URLs, emails, messages, and other text. It returns a risk score, severity label, explainable reasons, and practical next steps. Analysis is intentionally local in the browser; no input is sent to a server. The UI clearly frames results as heuristic guidance, not a guarantee of safety.

## Implementation approach

- **Runtime:** dependency-free Node.js HTTP server on port 3000 serving static files from `public/`.
- **Frontend:** semantic HTML, CSS, and vanilla JavaScript to keep the project easy to run and audit.
- **Detector engine:** deterministic client-side heuristics for urgency, credential/payment requests, suspicious URL structure, URL shorteners, punycode, raw IP hosts, risky file extensions, and message pressure. Scores are clamped to 0–100 and converted into Low, Needs a look, High, or Critical severity.
- **Privacy:** user content never leaves the page. History is limited to the current browser session via `sessionStorage`; no analytics, login, or external API.
- **Routing:** one page at `/`, declared in `public/manus-routes.json`.

## Project structure

- `server.js` - small static-file server with SPA fallback and safe path handling.
- `public/index.html` - app shell, accessible form, result panel, sample cards, and education copy.
- `public/styles.css` - visual system, responsive layout, status colors, and motion.
- `public/app.js` - detector heuristics, state, result rendering, samples, and session history.
- `public/manus-routes.json` - route manifest required by the Webdev runtime.
- `app.config.ts` - project logo metadata.
- `TODO.md` - outcome-oriented acceptance items.

## Design direction

- **Design movement:** editorial security console - a calm, information-dense instrument inspired by airport wayfinding and modern incident-response dashboards, not a neon hacker cliché.
- **Core principles:** explain before alarming; high signal-to-noise; progressive disclosure; privacy is visible in the interface.
- **Color philosophy:** ink navy and warm paper create trust and focus; cyan is the ownable PhishGuard signature used for navigation and active states; amber, coral, and mint are reserved for risk semantics.
- **Layout paradigm:** a split “briefing desk” composition: an editorial left rail sets context while the analyzer and evidence panels occupy a wider working surface. On small screens it collapses into a linear reading flow.
- **Signature elements:** a compact shield-and-signal wordmark, a ruler-like risk meter with tick labels, and numbered evidence rows that read like a case file.
- **Interaction philosophy:** every action explains what it does; sample inputs lower the activation energy; results show evidence rather than only a verdict; destructive-looking actions are avoided.
- **Animation:** short ease-out reveals for the result panel and meter, a subtle pulse on the local-analysis badge, and no looping motion that competes with warning content. Respect `prefers-reduced-motion`.
- **Typography system:** Plus Jakarta Sans for readable UI text paired with Space Grotesk for technical labels and display headings. Strong hierarchy uses compact uppercase metadata, oversized but restrained headings, and generous line-height for explanations.
- **Brand essence:** “A calm second opinion for suspicious messages, before you click.” Personality: precise, protective, candid.
- **Brand voice:** headlines are direct and reassuring; CTAs are action-led. Example lines: “Pause. Inspect. Decide.” and “The result is a signal, not a verdict.”
- **Wordmark & logo:** the “P” is built as a shield outline with a single cyan signal notch, paired with the PhishGuard name in a custom-styled wordmark.
- **Signature brand color:** electric cyan `#5ee7d2`, used sparingly as the unmistakable PhishGuard signal.

## Required behavior

The analyzer must support pasted free-form text, show an empty state before analysis, include representative samples, provide score/severity/reasons/next steps, be responsive and accessible, and communicate that the result is advisory and heuristic.
