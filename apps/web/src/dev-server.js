import { createReadStream } from 'node:fs';
import { stat } from 'node:fs/promises';
import { createServer } from 'node:http';
import { extname, join, normalize } from 'node:path';

const port = Number.parseInt(process.env.WEB_PORT ?? '5173', 10);
const root = join(process.cwd(), 'apps/web');

const contentTypes = new Map([
  ['.css', 'text/css; charset=utf-8'],
  ['.html', 'text/html; charset=utf-8'],
  ['.js', 'text/javascript; charset=utf-8']
]);

createServer(async (request, response) => {
  const requestedPath = new URL(request.url ?? '/', `http://${request.headers.host}`).pathname;
  const safePath = normalize(requestedPath).replace(/^\.\.(\/|\\|$)/, '');
  const filePath = safePath === '/' ? join(root, 'index.html') : join(root, safePath);

  try {
    const fileStat = await stat(filePath);
    if (!fileStat.isFile()) {
      response.writeHead(404).end('Not found');
      return;
    }

    response.writeHead(200, {
      'content-type': contentTypes.get(extname(filePath)) ?? 'application/octet-stream'
    });
    createReadStream(filePath).pipe(response);
  } catch {
    response.writeHead(404).end('Not found');
  }
}).listen(port, '0.0.0.0', () => {
  console.log(`Web dev server listening on http://0.0.0.0:${port}`);
});
