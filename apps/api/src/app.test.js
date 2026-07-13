import assert from 'node:assert/strict';
import { describe, it } from 'node:test';

import { createApp } from './app.js';

describe('createApp', () => {
  it('responds to the health check', async () => {
    const server = createApp().listen(0);

    try {
      const address = server.address();
      if (address === null || typeof address === 'string') {
        throw new Error('Expected an ephemeral TCP server address.');
      }

      const response = await fetch(`http://127.0.0.1:${address.port}/health`);
      const body = await response.json();

      assert.equal(response.status, 200);
      assert.equal(body.status, 'ok');
      assert.equal(body.service, 'api');
      assert.equal(body.milestone, 'Milestone 1');
      assert.equal(typeof body.timestamp, 'string');
    } finally {
      await new Promise((resolve, reject) => {
        server.close((error) => {
          if (error) {
            reject(error);
            return;
          }
          resolve(undefined);
        });
      });
    }
  });
});
