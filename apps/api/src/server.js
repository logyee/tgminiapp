import { createApp } from './app.js';

const port = Number.parseInt(process.env.PORT ?? '3000', 10);
const host = process.env.HOST ?? '0.0.0.0';

createApp().listen(port, host, () => {
  console.log(`API server listening on http://${host}:${port}`);
});
