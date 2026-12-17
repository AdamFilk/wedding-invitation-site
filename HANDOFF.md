# Handoff: ship the static invite with a Google Sheet backend

Read `CLAUDE.md` first. `current/index.html` is the site and the visual and motion spec.

## Architecture

```
Guest → shared link → static site (Vercel) → POST → Apps Script → Google Sheet
                                                         └→ optional email per RSVP
```

- **One shared link** for every guest. No personal links, view tracking, admin page or database.
- **Frontend:** `current/` deployed as a static project on Vercel. No framework, no build step.
- **Backend:** `apps-script/Code.gs`, a Google Apps Script web app bound to a Sheet. Each RSVP becomes a row in the `RSVPs` tab: Submitted at, Name, Attending, Guests, Message.

### How the form talks to the backend

- `RSVP_ENDPOINT` at the top of the main `<script>` in `index.html` holds the `/exec` URL. If it's empty, the form runs in demo mode and saves to localStorage.
- The body is JSON sent as `text/plain;charset=utf-8`, which avoids a CORS preflight.
- If the browser can't read the Apps Script redirect, the form sends again with `mode:'no-cors'`. The guest still sees the thank-you screen.
- A hidden `website` field is a honeypot. Code.gs silently drops any submission that fills it.
- Code.gs trims and caps every field and limits guests to 1–10. It puts a `'` in front of any text starting with `= + - @`, so guest input can't run as a Sheet formula.

## Backend setup (do this by hand)

1. Create a Google Sheet. Any name, for example "Wedding RSVPs".
2. In the Sheet, open **Extensions → Apps Script**. Replace the editor contents with `apps-script/Code.gs` and save.
3. Optional email on each RSVP: open **Project Settings → Script properties** and add `NOTIFY_EMAIL` = the address to notify.
4. Click **Deploy → New deployment**, set the type to **Web app**, set **Execute as: Me** and **Who has access: Anyone**, then deploy. Approve the permissions prompt (Sheets, plus Gmail if you set `NOTIFY_EMAIL`).
5. Copy the web app URL ending in `/exec` into `RSVP_ENDPOINT` in `current/index.html`. Open the URL in a browser first: it should show `{"ok":true,"status":"RSVP endpoint is live"}`.
6. **After any edit to Code.gs**, go to **Deploy → Manage deployments → Edit → Version: New version → Deploy**. The `/exec` URL stays the same, but it keeps running the old code until you do this.

Smoke test: send one RSVP from the live site. A row should appear in the `RSVPs` tab, which is created with a bold, frozen header on the first submit.

## What's built

| Piece | Where | Notes |
|---|---|---|
| Couple content | `current/config.js` | Every name, date, venue detail, event, dress-code color and the RSVP deadline. The page builds its text from it |
| Link preview | `<head>` of `current/index.html`, `current/og.jpg` | Hand-written tags, because previews don't run JS. `og.jpg` has no names, so it doesn't change with the config |
| Favicons | `current/favicon-32.png`, `current/apple-touch-icon.png` | Built from the seal |
| Calendar | "Add to calendar" (Google) and "Download .ics" buttons | Both are built from `date`, `endsAt`, the couple's first names and the venue address in the config |
| Music | `current/audio/song.mp3` (you add it) | Off by default. The toggle appears top right after the seal tap, and only if the file exists. It pauses when the tab is hidden |
| Caching | `vercel.json` (repo root) | `/img/*` is cached for a year as `immutable`. If you replace an image, give it a new file name |

To rebuild `og.jpg` and the favicons after changing the art: `python3 scripts/make-share-images.py`.

Don't change the visual design or any animation.

## Before launch (your checklist)

1. Put the real details in `current/config.js`. Set `footerNote` to `''` to remove the "Sample invitation" line.
2. Update the hand-written `<head>` tags in `current/index.html` (title, description, og:*, twitter:*) to match, and replace `https://example.com` with the real domain.
3. Do the backend setup above and paste the `/exec` URL into `RSVP_ENDPOINT`.
4. Optional: add `current/audio/song.mp3`. Keep it small (a ~2–3 MB, 128 kbps mp3 is plenty); it only downloads when a guest turns music on.
5. Deploy (below), then run the acceptance checklist.

## Deploy

- Vercel project `wedding-invitation-site` is connected to GitHub `AdamFilk/wedding-invitation-site`. Every push to `main` deploys to production; other branches get preview URLs. Don't deploy by hand with the CLI.
- Settings live in the root `vercel.json` (`outputDirectory: current`, no build). In the dashboard keep Root Directory `.` and preset **Other**.
- The `<head>` share tags in `current/index.html` point at `https://johnandjo.vercel.app`. If the domain changes, update them (`og:url`, `og:image`, `twitter:image`). Check the tags with Facebook's Sharing Debugger. WhatsApp caches previews per link, so after a change test with a fresh URL (for example add `?v=2`).
- Domain (bought at GoDaddy): add it in Vercel, then in GoDaddy DNS set:
  - an `A` record for `@` → `76.76.21.21`
  - a `CNAME` for `www` → `cname.vercel-dns.com`

  Check the current values in Vercel's domain settings, since they can change.

## Known limitation

If a browser can't read the Apps Script response, the first POST has usually already added the row, and the no-cors retry adds it a second time. If duplicates show up in the Sheet, have the form send a `crypto.randomUUID()` id and make Code.gs skip ids it has already seen.

## Acceptance checklist

- [ ] Looks and moves exactly like it does now at 390px: layout, spacing, fonts, every animation in the CLAUDE.md inventory.
- [ ] Works with reduced motion turned on.
- [ ] An RSVP from the live site adds a row to the Sheet, and the email arrives if `NOTIFY_EMAIL` is set.
- [ ] A dead or offline endpoint shows the "Couldn't send" note and keeps the guest's input.
- [ ] The WhatsApp link preview shows the couple's names and the door art.
- [ ] Lighthouse mobile performance ≥ 85. Gate images are preloaded and everything below the fold is lazy-loaded.
- [ ] Tested in WhatsApp's and Instagram's in-app browsers on iOS and Android.
