import { cp, mkdir, rm, writeFile } from 'node:fs/promises';

const releaseDir = 'release/tgminiapp-web';

await rm(releaseDir, { force: true, recursive: true });
await mkdir(releaseDir, { recursive: true });
await cp('apps/web/index.html', `${releaseDir}/index.html`);
await writeFile(
  `${releaseDir}/README.txt`,
  [
    'tgminiapp-web package',
    '',
    'How to view:',
    '1. Copy this tgminiapp-web folder to another computer.',
    '2. Open index.html directly in a browser for UI preview.',
    '3. For API health checks, run the API separately and expose /health on the same origin or behind a proxy.',
    '',
    'Telegram production note:',
    'Deploy index.html to an HTTPS static host before opening it from a Telegram Bot Mini App button.'
  ].join('\n')
);

console.log(`Packaged web app at ${releaseDir}/index.html`);
