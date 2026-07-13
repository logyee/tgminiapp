# Database Design

## Database Strategy
Use a relational database as the default persistence layer for MVP planning. PostgreSQL is the recommended baseline unless deployment constraints require another managed relational option.

## Conceptual Entities
- users: verified Telegram-linked application users.
- sessions: short-lived authenticated application sessions or refresh/session metadata.
- user_profiles: optional product-facing profile attributes separated from authentication identity.
- domain_records: placeholder for core product entities once the product domain is defined.
- audit_events: security-sensitive or operationally important changes.
- analytics_events: optional server-side event capture or delivery queue if analytics is not fully vendor-managed.

## Draft User Table Fields
- id: internal stable UUID or equivalent primary key.
- telegram_user_id: unique Telegram user identifier after validation.
- username: optional Telegram username snapshot.
- first_name: optional Telegram first name snapshot.
- last_name: optional Telegram last name snapshot.
- language_code: optional Telegram language code.
- created_at: creation timestamp.
- updated_at: update timestamp.
- last_seen_at: last verified access timestamp.

## Draft Session Table Fields
- id: primary key.
- user_id: foreign key to users.
- session_hash: hashed session identifier if server-side sessions are used.
- issued_at: issue timestamp.
- expires_at: expiration timestamp.
- revoked_at: optional revocation timestamp.
- client_platform: optional Telegram platform hint.

## Migration Principles
- All schema changes must be expressed as versioned migrations.
- Migrations must be reversible where practical.
- Destructive migrations require backup and rollback plans.
- Production migrations should be tested against realistic data volume in staging.

## Data Governance
- Store only data required for product, security, analytics, legal, or support needs.
- Avoid storing raw Telegram `initData` beyond short-lived diagnostic windows.
- Define retention periods before production launch.
- Support deletion workflows if required by applicable privacy obligations.
