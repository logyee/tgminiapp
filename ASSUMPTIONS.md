# Assumptions and Open Questions

## Product Assumptions
- The product is a Telegram Mini App, but the exact domain, target users, monetization model, and core user journeys are not yet specified.
- The app will run inside Telegram clients and may also need a fallback browser experience for development, QA, or unsupported clients.
- The initial release should prioritize a small, secure, observable MVP rather than broad feature coverage.

## Technical Assumptions
- A web frontend will be used for the Telegram Mini App surface.
- A backend service will validate Telegram WebApp initialization data, own business logic, and protect privileged operations.
- Persistent data will be stored in a relational database unless future requirements indicate a document, graph, or event-store model is more appropriate.
- The repository currently contains no application implementation, so architecture choices are provisional and should be revisited before Milestone 1 coding starts.

## Security Assumptions
- Telegram `initData` validation is mandatory for authenticated app usage.
- Client-provided Telegram user data must be treated as untrusted until verified by the backend.
- Secrets will be stored outside source control using environment variables or a managed secrets system.

## Analytics Assumptions
- Analytics must avoid collecting unnecessary personally identifiable information.
- Event names and properties should be stable, versioned, and documented before instrumentation.

## Unresolved Business Questions
1. What is the app's primary user problem and value proposition?
2. Who are the target users and geographic markets?
3. What are the core MVP features and what is explicitly out of scope?
4. Will the app require payments, subscriptions, ads, referrals, or token/points mechanics?
5. What Telegram bot account, branding, and launch channel will be used?
6. Are there age restrictions, regulated content, KYC, AML, gambling, health, finance, or other compliance constraints?
7. What languages and accessibility requirements are required for launch?
8. What retention, conversion, or revenue targets define MVP success?
9. What support, moderation, and abuse-response workflows are required?
10. What data retention, deletion, and export requirements must be honored?
