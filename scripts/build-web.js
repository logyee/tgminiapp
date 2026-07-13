import { cp, mkdir, rm } from 'node:fs/promises';

await rm('dist', { force: true, recursive: true });
await mkdir('dist/web', { recursive: true });
await cp('apps/web/index.html', 'dist/web/index.html');
