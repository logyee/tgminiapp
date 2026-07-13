# Analytics Plan

## Analytics Principles
- Track product decisions, not vanity metrics only.
- Minimize personal data collection.
- Keep event names and properties documented and stable.
- Distinguish product analytics from security audit logs.

## Core Event Taxonomy
- app_opened: Mini App frontend loaded.
- telegram_init_received: frontend detected Telegram initialization context.
- auth_validation_started: backend authentication validation requested.
- auth_validation_succeeded: backend accepted Telegram initialization data.
- auth_validation_failed: backend rejected Telegram initialization data.
- session_started: application session established.
- core_action_started: placeholder for primary product action once defined.
- core_action_completed: placeholder for primary product success once defined.
- error_shown: user-visible error occurred.

## Common Event Properties
- event_version.
- timestamp.
- environment.
- platform or Telegram platform hint.
- anonymous session identifier.
- internal user identifier only when necessary and permitted.
- error code for failure events.

## Metrics
- Daily active users.
- App open to authenticated session conversion.
- Authentication failure rate by platform.
- Core action completion rate once defined.
- Error rate and top error codes.
- Retention cohorts once the product journey is defined.

## Privacy Controls
- Do not send raw Telegram `initData` to analytics tools.
- Avoid usernames, names, phone numbers, or message content in analytics events.
- Prefer internal opaque identifiers over Telegram identifiers in analytics payloads.
- Document retention and deletion behavior before launch.
