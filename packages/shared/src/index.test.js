import assert from 'node:assert/strict';
import { describe, it } from 'node:test';

import { createHealthStatus } from './index.js';

describe('createHealthStatus', () => {
  it('returns a stable health payload for a service', () => {
    const status = createHealthStatus('api', new Date('2026-07-13T00:00:00.000Z'));

    assert.deepEqual(status, {
      status: 'ok',
      service: 'api',
      milestone: 'Milestone 1',
      timestamp: '2026-07-13T00:00:00.000Z'
    });
  });
});
