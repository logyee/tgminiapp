export const appMetadata = Object.freeze({
  name: 'tgminiappwork',
  milestone: 'Milestone 1',
  description: 'Telegram Mini App scaffold with health check and web shell.'
});

/**
 * @typedef {object} HealthStatus
 * @property {'ok'} status
 * @property {string} service
 * @property {string} milestone
 * @property {string} timestamp
 */

/**
 * Create a standard health check payload.
 *
 * @param {string} service
 * @param {Date} [now]
 * @returns {HealthStatus}
 */
export function createHealthStatus(service, now = new Date()) {
  return {
    status: 'ok',
    service,
    milestone: appMetadata.milestone,
    timestamp: now.toISOString()
  };
}
