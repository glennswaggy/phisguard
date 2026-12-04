# PhishGuard

**Pause. Inspect. Decide.** A calm second opinion for suspicious links and messages, before you click.

PhishGuard is a browser-based phishing checker. Paste a suspicious URL, email, or text message and it returns a risk score, a severity label, the reasons it flagged, and a sensible next step. No account, no upload: the analysis runs entirely in your browser.

> PhishGuard uses simple heuristics. The result is a signal, not a verdict. When something matters, verify it through a website or contact method you already trust.

## Features

- **Instant local analysis.** Your pasted content is never sent to a server.
- **Explainable results.** Every score comes with the specific signals that triggered it.
- **Clear severity levels:**

  | Score | Label |
  |---|---|
  | 0 | Low concern |
  | 1-39 | Possible concern |
  | 40-69 | Needs a look |
  | 70-100 | High concern |

- **Sample cases** so you can see how the detector thinks.
- **Keyboard shortcut:** `Ctrl + Enter` (or `⌘ + Enter` on Mac) to analyze.
- **Shareable checks:** `/?content=your+text` pre-fills the analyzer and runs it (limited to 500 characters).
- **Responsive and accessible:** works on mobile, has visible focus styles and screen-reader labels, and respects reduced-motion settings.

## What it checks

| Signal | Example |
|---|---|
| Urgency or threats | "urgent", "account suspended", "30 minutes" |
| Requests for sensitive info | password, login, credit card, bank account |
| Payment or money requests | invoice, fee, refund, wire, crypto |
| Insecure or disguised links | `http://`, `hxxp://` |
| Shortened links | bit.ly, tinyurl, t.co |
| Lookalike brand names | paypa1, micros0ft, g00gle, amaz0n |
| Pressure to act | verify, confirm, click, download |
| Raw IP addresses | `http://192.0.2.44/login` |

### Try these

All of these use reserved test domains, so none of them lead anywhere real.

```
http://paypa1-login.example/verify-account          → High concern
hxxp://micros0ft-support.example/password-reset     → Needs a look
http://192.0.2.44/secure/login                      → Needs a look
https://docs.example.com/q3-report                  → Low concern
```

## Run it locally

You need [Node.js](https://nodejs.org/) 18 or newer. There are no dependencies to install.

```bash
git clone https://github.com/glennswaggy/phisguard.git
cd phisguard
npm start
```

Then open <http://localhost:3000>. Set the `PORT` environment variable to use a different port.

## Deploy

The app is fully static, so any static host works. The repo includes a `vercel.json` that publishes only the `public/` folder and adds basic security headers.

**Vercel:** import the repo at [vercel.com/new](https://vercel.com/new), set the Framework Preset to **Other**, and deploy. No build command is needed.

## Project structure

```
phisguard/
├── public/
│   ├── index.html     # Page layout, analyzer form, samples, method notes
│   ├── styles.css     # Visual design, responsive layout, risk colors
│   └── app.js         # Detection rules, scoring, and result rendering
├── js/
│   └── server.js      # Small dependency-free static server for local use
├── vercel.json        # Vercel hosting config
└── package.json
```

The detection rules live in the `analyze()` function in `public/app.js`. Each rule is a pattern, a point value, and a plain-language reason.

## Limitations

PhishGuard matches patterns in text. It does not visit links, check domain reputation, or know who sent a message. That means:

- It can miss tricks such as `https://paypal.com.account-verify.example`, `https://real-site.com@fake-site.example`, and punycode lookalike domains.
- Common words like "now" or "open" can raise the score of harmless messages.
- A low score does **not** mean a message is safe.

## Privacy

Everything you paste stays in your browser. PhishGuard has no analytics, no accounts, and no backend API. The only outside request the page makes is to Google Fonts, for the typefaces.
