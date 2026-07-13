import { createServer } from 'node:http';

import { createHealthStatus } from '../../../packages/shared/src/index.js';

/**
 * @typedef {import('node:http').IncomingMessage} IncomingMessage
 * @typedef {import('node:http').ServerResponse} ServerResponse
 */

/**
 * @param {ServerResponse} response
 * @param {number} statusCode
 * @param {unknown} body
 */
function sendJson(response, statusCode, body) {
  response.writeHead(statusCode, {
    'content-type': 'application/json; charset=utf-8',
    'cache-control': 'no-store',
    'x-content-type-options': 'nosniff'
  });
  response.end(JSON.stringify(body));
}

/**
 * @param {IncomingMessage} request
 * @param {ServerResponse} response
 */
export function requestHandler(request, response) {
  if (request.method === 'GET' && request.url === '/health') {
    sendJson(response, 200, createHealthStatus('api'));
    return;
  }

  sendJson(response, 404, { error: 'not_found' });
}

export function createApp() {
  return createServer(requestHandler);
}
