# Wedding Invitation Site

Animated digital wedding invitation for an Indian couple. The look keeps Indian touches (palace doors, arch, florals), but the content is culture-neutral by default. Guests open one shared link (usually over WhatsApp), tap a wax seal, two palace doors swing open, and they scroll through the invite and RSVP.

The site is the static page in `current/`, deployed as-is on Vercel. RSVPs POST to a Google Apps Script web app that appends a row to a Google Sheet. See `HANDOFF.md` for setup and remaining work.

```
Guest → shared link → static site (Vercel) → POST → Apps Script → Google Sheet (+ optional email)
```

## Repo layout

```
current/            The site, served as-is (root vercel.json sets outputDirectory: current).
  index.html        All markup, CSS and JS in one file
  config.js         Every couple-specific detail (names, dates, venue, events…). Edit here, not in index.html
  og.jpg, favicon-32.png, apple-touch-icon.png  Built by scripts/make-share-images.py
  audio/song.mp3    Optional background music (not in the repo until the couple picks a song)
  img/              Processed WebP assets (transparent where needed)
apps-script/
  Code.gs           RSVP backend. Pasted into the Sheet's Apps Script editor, not deployed from here
scripts/
  process-assets.py How the raw Gemini images were cut out, mirrored and compressed (round 1, needs OpenCV)
  process-round2.py Same cutout with numpy + Pillow only: `python3 scripts/process-round2.py <folder>` for the round 2 art
  gemini-asset-brief.md  Prompts used to generate the art
  make-share-images.py   Builds og.jpg and the favicons from the gate art
vercel.json         Serves current/, cache headers for /img/*. Vercel deploys on every push to main
HANDOFF.md          Backend setup, launch checklist, deploy
```

Preview with `npx serve current` (it fetches images by relative path, so `file://` won't work everywhere). With `RSVP_ENDPOINT` empty, the form runs in demo mode and saves to localStorage.

## Ground rules

- **Keep it static.** Plain HTML, CSS and JS in `current/`. No framework, bundler, build step or database unless asked.
- **The look and motion are the spec.** Don't redesign, swap fonts, change the palette or simplify animations unless asked.
- Mobile first. Phones (<768px) get a 480px-max centered column; the gate is always full-screen. Tablet (≥768px) and desktop (≥1100px) styles live in one `TABLET & DESKTOP` style block near the end of `index.html`: full-width page, larger type, and two-column couple and venue sections on desktop. Add wide-screen changes there, inside `min-width` queries, so phones stay untouched.
- Keep `prefers-reduced-motion` support: doors fade instead of swinging, no petals, no reveals, nothing blurred. The overrides sit in the last `@media (prefers-reduced-motion)` block so they win the cascade.
- The bride's name is real (Jyoutee Shahi, "Jo"); the groom, dates and venue are still mock details (John Doe; The Ivory Garden House, a made-up venue on a real Bangkok street). Keep them in one config file so the couple's real details drop in later.
- One shared link for everyone. No personal links, view tracking or admin page.
- Don't assume ceremony traditions. Event names, story text, dress code and the optional Hindi blessing all come from `config.js`. An event without an `icon` shows its time large instead. New art prompts are in `scripts/gemini-asset-brief.md` (Round 2).
- Guest text goes into a Sheet: keep the formula guard (`safe_`) in `Code.gs` on every free-text column.
- After editing `Code.gs`, redeploy it as a new version, or the live `/exec` URL keeps running the old code.
- Test in WhatsApp's and Instagram's in-app browsers. They're where most guests open the link.

## Design tokens (from `current/index.html`)

| Token | Value | Use |
|---|---|---|
| `--cream` | `#fbf6ec` | page background |
| `--ivory` | `#fffaf1` | inputs, buttons, cards |
| `--sand` | `#f3e7d3` | soft fills |
| `--tan` | `#dcc3a0` | borders, timeline line |
| `--caramel` | `#8a6642` | eyebrows, small text (deepened from `#a57d55` for 4.5:1 contrast) |
| `--brown` | `#6e5038` | prose |
| `--ink` | `#4a3424` | headings, float button |
| `--gold` | `#bf9440` | accents, lines, dots (decorative only, 2.6:1: never behind or as small text) |
| `--gold-d` | `#8d6a2a` | filled states with white text: selected chips, button hover, music on, Send (5:1) |
| `--gold-l` | `#e3c47e` | light gold |
| `--blush` | `#eab9a3` | swatch |

Spacing: 8 / 16 / 24 / 40 / 64 / 96px. Sections use 80px vertical padding.

Type:
- Pinyon Script for names and script headings (44–60px)
- Cormorant Garamond italic for h2 (34px) and prose (19px)
- Jost for UI (eyebrows 11px, +0.32em tracking, uppercase)
- Tiro Devanagari Hindi for "॥ शुभ विवाह ॥"

Easing: `cubic-bezier(.2,.75,.2,1)`.

## Animation inventory (all must survive the port)

1. **Gate:** doors fade in once images decode. Seal breathes with a pulsing ring. Each door is a 3D slab (`.face`, a thick `.edge` with a gold inlay, a darkened `.back`; thickness `--t`). On tap: seal scales out, the doors unlatch about 5°, hold, then swing heavily to ±100° over 3.1s (`swingL`/`swingR`, `perspective:2200px`) while the front faces darken. Warm light (`.spill`) opens through the seam, the gate backdrop clears so the blurred hero shows through, the stage scales to 1.22 from 0.9s (moving through the doorway), and the gate fades at 2.6s and is removed at 3.4s. A petal burst fires from the center.
2. **Hero:** waits behind the doors out of focus and at 1.1 scale (`body.veil`). At 1.3s it pulls into focus like an iPhone unlock: each hero image has a tiny pre-blurred twin (`img/*-soft.webp`) that crossfades out. Never animate `filter: blur` on the whole hero; under the 3D doors it dropped ~30 frames. Then: corner florals bloom from the corners and keep swaying; the names are written in ink word by word (soft mask sweep, pen time scales with word length); the gold & pops in; a light band sweeps the arch art (masked by the art via `--arch-img`) and the & and date shimmer every 7s; countdown digits roll when they change. Long names shrink to fit the arch (`--len`). Focus moves to the names when the gate is removed. Desktop with a mouse: hero layers tilt toward the cursor (`--mx/--my`, CSS `translate`).
3. **Petals:** canvas with 8 watercolor sprites (`img/petal-*.webp`). A burst uses gravity and drag, then a slow fall. Density and opacity are set in one `PETALS` object in `index.html`. About 7 ambient petals (up to 11 on wide screens) sway, with a fake 3D flip via `scaleX(cos)`.
4. **Scroll reveals:** an IntersectionObserver adds `.in` to `.rv` elements. Default: wipe top-to-bottom while rising (`rise`). Headings: eyebrow letters draw together, the h2 writes in word by word (`ink`). Masks are dropped in the last keyframe so nothing stays composited. Delays via `.dl1`–`.dl3` (`--dl`).
5. **Timeline:** the gold line's `scaleY` follows scroll progress with a glowing bead riding its tip; dots pop in; event text slides in from its side; icons drop in with two gold sparkles.
6. **Couple:** the ivory disc grows in, the couple rises into it (individual `translate`/`scale`, so the JS parallax on `transform` stays free), a gold ring draws round it, then the slowly rotating dashed ring fades in. No clip-path: a cropped window read as a bug.
7. **Venue:** the image zooms from 1.12 to 1, then drifts slowly (24s) while warm evening light fades in. Dress-code swatches start stacked in the middle and fan out like fabric samples.
8. **Floating RSVP pill:** appears after the hero and hides while the RSVP section is in view.
9. **RSVP:** the card unfolds like a letter (rotateX from the top). Guest-count field hides when declining. Accepting shows the thank-you with a wax-seal stamp, ripple and petal burst.
10. **Footer finale:** the seal stamps in with a ripple, the short names write themselves, and a last gentle petal shower falls once.

All of 2–10 live in the `MOTION` style block inside `@media (prefers-reduced-motion:no-preference)`, so reduced-motion guests get the finished page with nothing moving.

## Asset notes

- `door-r.webp` is a mirror of `door-l.webp`. Left uses `object-position:100% 50%`, right uses `0 50%`, so the seam stays centered on any aspect ratio.
- `corner-r.webp` is a mirror of `corner.webp`. Use it, don't flip with CSS transforms, because flipping around the corner origin pushes it off-screen.
- Icons have different aspect ratios. They sit in a fixed 104px-tall box with `object-fit:contain`.
- `paper.webp` is a seamless tile.
- Round 2 (culture-neutral) art: icons `ceremony`, `ceremony-arch`, `dinner`, `music`, `cake`, `brunch`, `party`; `venue-neutral.webp` (the default venue, set in `config.js` `venue.image`); `arch-neutral.webp` + `-soft` (switch with `config.js` `arch`). The Indian originals (`venue.webp` palace, `arch.webp`, `haldi`, `mehendi`, `sangeet`, `wedding`) stay available.
- Cutouts: the cutout clears large enclosed white areas (ring holes, arch interiors). Near-white subjects like the cake's icing must skip that (`NO_HOLES` in `process-round2.py`). Check new cutouts on a dark background.
- `corner-soft.webp`, `corner-r-soft.webp`, `arch-soft.webp` are 120px, pre-blurred copies for the hero focus pull. Regenerate them if the hero art changes (resize to 120px wide, Gaussian blur ~2px with premultiplied alpha so edges don't go dark).
