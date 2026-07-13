# tgminiappwork

Telegram Mini App project scaffold. The web app is now a directly usable single-file HTML implementation at `apps/web/index.html`, so it can be opened in a browser for preview or deployed as a static HTTPS page for Telegram Bot launch.

## Implemented HTML Functions

- Telegram WebApp environment detection with browser-preview fallback.
- Telegram theme synchronization when opened inside Telegram.
- API health check against `/health` for backend smoke testing.
- Requirement draft form saved to `localStorage`.
- In-page event log for user actions and diagnostics.
- Diagnostics JSON export for support/debugging.

## Project Structure

- `apps/web/index.html`: self-contained HTML/CSS/JavaScript Mini App implementation.
- `apps/web/src/dev-server.js`: tiny local static server for the HTML file.
- `apps/api`: Node.js backend scaffold with `/health` endpoint.
- `packages/shared`: shared application metadata and health payload helper.
- `docs`: approved Milestone 0 planning documents.
- `types`: local ambient type shims used because the scaffold intentionally avoids external dependencies.

## Commands

```bash
npm run dev:web      # serve the HTML app locally at http://localhost:5173
npm run dev:api      # serve the backend health endpoint locally at http://localhost:3000/health
npm run build        # copy the single HTML app into dist/web/index.html
npm run package:web  # create release/tgminiapp-web for copying to another computer
npm run lint         # run ESLint
npm run typecheck    # run TypeScript checkJs validation
npm run test         # run Node's built-in test runner
```

## Copy to Another Computer

Yes. Run `npm run package:web`, then copy the generated `release/tgminiapp-web` folder to another computer and open `index.html` in a browser. This works for UI preview because the Mini App is a self-contained HTML file. If you need the API health-check button to succeed on the other computer, run or deploy the API separately so `/health` is reachable from the page.

## Milestone Boundary

This implementation intentionally does not perform backend Telegram `initData` validation yet. It can display client-side Telegram context for preview/debugging, but trusted authentication, sessions, persistence, and product-specific MVP flows should be implemented in the next milestone.
