# MASTER From 0 to Hero Universal KB (2026)

Version: 1.1
Last updated: 2026-05-10 (recertified)
Status: Canonical working document for all future projects. Recertified against current primary standards pages.

This is the single all-inclusive file to start from every time.

## 0. Mandatory Reuse Protocol (Apply At Every New Project Start)

Use this protocol before writing production code:

1. Copy section 24 (Project Kickoff Blueprint) into the new project planning doc.
2. Complete threat model and data classification before building auth, payment, or storage logic.
3. Choose stack using section 18 (Stack Decision Matrix) and document why.
4. Enable section 22 (Quality and Security Gates) in CI from day 1.
5. Execute section 23 (Release Readiness Gate) before first public launch.
6. After first milestone, update this file with lessons learned and incident outcomes.

## 1. Mission and Optimization Targets

- Security first: prevent data leaks, account takeover, fraud, supply-chain compromise.
- Build once, run everywhere: web/mobile/desktop capability with shared logic.
- AI-assisted speed with strict human verification.
- Reliability by design: SLOs, backups, restore drills, incident response.
- Global readiness from day 0: i18n, accessibility, locale-safe formatting.
- Economic clarity: free-tier aware decisions with explicit scale-up path.

## 2. Golden Rules (Non-Negotiable)

- Validate all external input server-side.
- Assume breach and apply least privilege.
- Encrypt in transit and at rest by default.
- Never store secrets in code, logs, or client bundles.
- Authentication, authorization, and auditing are product features, not extras.
- AI-generated code is third-party code and must be reviewed and tested.
- If it is not observable, it is not production-ready.
- If it is not backup-tested, it is not safe.

## 3. Universal Architecture Principles

- API-first contracts (OpenAPI/GraphQL schemas).
- Strict boundary validation and typed payloads.
- Modular monolith by default; split to services only when needed by scale/team boundaries.
- Event-driven patterns for cross-domain workflows and auditability.
- Feature flags for progressive delivery.
- Tenant isolation in schema/data/policy for B2B and enterprise readiness.

## 4. Build Once, Run on Many Platforms

### Core strategy
- Web-first frontend with responsive and accessible UX.
- Shared domain and validation logic across clients.
- Platform adapters only where native features are required.

### Typical options
- Web: Next.js or equivalent TS stack.
- Mobile: PWA or React Native/Expo when deeper device APIs are required.
- Desktop: Tauri/Electron only when native packaging is needed.
- Backend: Node/Go/Python/.NET with typed contracts and secure defaults.

### Game and realtime extension
- Use authoritative server for competitive multiplayer or high-value state.
- Keep game simulation separate from UI/presentation.
- Validate anti-cheat and telemetry server-side.

## 5. Security Core (No Data Leaks)

### Identity and authentication
- Prefer passkeys (WebAuthn/FIDO2) for phishing resistance.
- Add OAuth2/OIDC for federation and enterprise SSO.
- Use short-lived access tokens and rotating refresh tokens.
- Enforce step-up MFA for risky actions.

### Authorization
- Deny by default.
- RBAC + ABAC when role-only checks are insufficient.
- Enforce tenant and row-level access boundaries.

### API and app protection
- Input schema validation for every endpoint.
- Rate limits, abuse detection, and bot protections.
- CSP, HSTS, strict transport, secure cookie/session settings.
- Signed webhooks with replay prevention.

### Cryptography
- TLS 1.3 everywhere.
- KMS-managed keys for encryption at rest.
- Field-level encryption/tokenization for high-sensitivity data.
- Password hashing with Argon2id/scrypt/bcrypt modern settings.

### Secure SDLC and supply chain
- Lock dependencies and maintain update cadence.
- CI SAST + dependency + container scans.
- SBOM generation for releases.
- Artifact signing and provenance verification.

## 6. Privacy and Compliance by Design

- Data minimization and purpose limitation.
- Data retention rules per data class.
- Account deletion and legal erasure workflows.
- Immutable audit logs for privileged actions.
- Consent records with policy versioning.

Framework mapping:
- OWASP ASVS 5.0.0 and OWASP Top 10:2025 for app security controls.
- NIST SSDF for secure development lifecycle.
- NIST 800-63B for identity assurance.
- NIST CSF 2.0 for organizational governance.

## 7. AI and Agentic Development Knowledge Base

### Operating model
- Use AI to accelerate scaffolding, refactors, tests, and docs.
- Keep humans as decision owners for security, compliance, and architecture.
- Require source-backed reasoning for critical design choices.

### Prompting and context strategy
- Provide constraints, architecture context, and acceptance criteria explicitly.
- Ask AI for alternatives with tradeoffs, not single-path advice.
- Request threat scenarios and abuse-case analysis per feature.

### Safe AI coding pipeline
1. Scope task and constraints.
2. Generate minimal patch.
3. Run static checks and tests.
4. Security review for auth/data/payment changes.
5. Observability and rollback readiness.
6. Merge with documented rationale.

### High-risk patterns to block
- Secret handling in prompts or generated code.
- Hallucinated SDK methods or APIs not in docs.
- Disabled validation/auth checks for speed.
- Direct SQL/string-concatenated queries.
- Logging tokens, PII, or payment-sensitive fields.

### AI governance checklist
- Prompt and output review for sensitive data exposure.
- Provenance notes in PR for substantial AI-generated changes.
- Mandatory human approval for auth/payment/security modules.

## 8. Internationalization and Localization (i18n) Excellence

- Externalize all user-facing strings.
- Use ICU MessageFormat and CLDR-aware formatting.
- Never concatenate localized phrase fragments.
- Support RTL text and mirrored layouts where applicable.
- Handle locale fallback deterministically.
- Design forms for global names/addresses/time zones.
- Use locale-safe sorting/collation.

## 9. Reliability and Observability

- Define service-level objectives (latency, availability, error budgets).
- Instrument traces, metrics, and structured logs with correlation IDs.
- Alert on SLO burn and customer-impacting signals.
- Practice incident response with runbooks and postmortems.

## 10. Backup, Restore, and Disaster Recovery

- Define RPO/RTO per service.
- Automate encrypted backups.
- Run scheduled restore drills in non-production.
- Document failover and rollback paths.
- Validate auth, DB, queue, and object-store recoverability.

## 11. Authentication, Email, and SMS Verification

- Primary auth: passkeys when possible.
- Fallback: OTP/email with strict anti-abuse controls.
- Signed single-use verification links with expiry and replay checks.
- SMS verification with attempt throttling and route cost controls.
- Step-up verification for account recovery and payout changes.

## 12. Payments, Marketplaces, Money Movement

- Use PCI-capable providers; avoid raw card handling.
- Apply idempotency keys to payment and transfer actions.
- Maintain immutable ledger entries and reconciliation jobs.
- Build refund/dispute workflows before launch.
- For marketplaces: segregate platform and seller funds, KYC/KYB as required.

## 13. Multiplayer and Multiuser Systems

- Separate real-time state from durable source of truth.
- Use authoritative servers for fairness and anti-cheat.
- Protect realtime channels with short-lived authenticated tokens.
- Monitor abuse, exploit signatures, and unusual economy behavior.

## 14. 2D and 3D Graphics Planning

- Define performance budgets (frame time, memory, draw calls).
- Use LOD and asset compression policy.
- Profile on target devices early and repeatedly.
- Separate visual quality from gameplay correctness.

## 15. Enterprise and Corporate Readiness

Expected capabilities:
- SSO/SAML, SCIM, RBAC, audit logs, data residency controls.
- Security/compliance evidence (SOC2, ISO, PCI, HIPAA where needed).
- Uptime commitments, support SLAs, incident communication discipline.

Implementation approach:
- Build tenant-aware architecture and policy enforcement from start.
- Keep admin features and privileged operations strongly audited.
- Maintain operational runbooks and security response templates.

## 16. Development Workflow and Branching

- Trunk-based development with short-lived branches.
- CI-required checks before merge.
- Feature flags to decouple release from deploy.
- Canary and progressive rollout for risky changes.
- Rollback scripts and DB migration rollback strategy.

## 17. Testing Strategy (Practical and Complete)

- Unit tests for domain logic and security-critical rules.
- Integration tests for API/auth/storage/payment paths.
- End-to-end tests for user-critical journeys.
- Contract tests for external integrations.
- Load and soak testing for high-risk endpoints.
- Chaos/failure injection where reliability matters.

## 18. Stack Decision Matrix (Default Choices + Alternatives)

### Startup speed (FREE-friendly)
- Frontend: Next.js + TypeScript
- Backend: Node.js/TypeScript or FastAPI
- Data/Auth: Supabase or Firebase
- Hosting: Vercel Hobby and/or Cloudflare Workers

### Compliance-heavy enterprise
- Backend: Go/.NET/Java services with policy layer
- Identity: Auth0 or enterprise OIDC
- Infra: VPC isolation, KMS, SIEM, IaC, policy-as-code

### Game + service hybrid
- Runtime: Unity/Unreal
- Services: authoritative game backend + API services
- Separate economy/auth/payments from simulation loop

## 19. FREE and Paid Services Snapshot (2026-05-10 recertified)

Prices and limits evolve; verify before commitment and before launch.

### Compute, edge, and app hosting
- Supabase
  - FREE: yes
  - Paid entry: Pro from about 25 USD/month
  - Link: https://supabase.com/pricing
- Firebase
  - FREE: Spark quotas
  - Paid: Blaze pay-as-you-go
  - Link: https://firebase.google.com/pricing
- Cloudflare Workers
  - FREE: yes
  - Paid: plan and usage-based options
  - Link: https://workers.cloudflare.com/pricing
- Vercel
  - FREE: Hobby
  - Paid entry: Pro about 20 USD/month + usage
  - Link: https://vercel.com/pricing
- AWS
  - FREE: free tier available for many core services
  - Paid: usage-based
  - Link: https://aws.amazon.com/free/
- Google Cloud
  - FREE: free tier and free trial credits
  - Paid: usage-based
  - Link: https://cloud.google.com/free
- Azure
  - FREE: free account and limited free services
  - Paid: usage-based
  - Link: https://azure.microsoft.com/free/

### Identity and access
- Clerk
  - FREE: Hobby
  - Paid entry: Pro around 20 USD/month
  - Link: https://clerk.com/pricing
- Auth0
  - FREE: available with MAU limits
  - Paid entry: Essentials around 35 USD/month (plan-dependent)
  - Link: https://auth0.com/pricing
- Okta Customer Identity
  - FREE: developer plan availability varies by region/time
  - Paid: enterprise/MAU-based plans
  - Link: https://www.okta.com/pricing/
- AWS Cognito
  - FREE: limited MAU tier
  - Paid: MAU and feature-based
  - Link: https://aws.amazon.com/cognito/pricing/

### Database and caching
- Neon (Postgres)
  - FREE: yes
  - Paid: usage and plan tiers
  - Link: https://neon.tech/pricing
- PlanetScale (MySQL)
  - FREE: plan availability can change
  - Paid: plan tiers for scale and enterprise
  - Link: https://planetscale.com/pricing
- MongoDB Atlas
  - FREE: M0 free cluster
  - Paid: dedicated/usage tiers
  - Link: https://www.mongodb.com/pricing
- Redis Cloud
  - FREE: limited free database tier
  - Paid: memory/performance tiers
  - Link: https://redis.io/pricing/

### Messaging, email, SMS, and notifications
- Twilio
  - FREE: trial and selected free usage
  - Paid: usage-based by channel/region
  - Link: https://www.twilio.com/en-us/pricing
- SendGrid (Twilio)
  - FREE: starter quota
  - Paid entry: tiered monthly plans
  - Link: https://sendgrid.com/pricing/
- Resend
  - FREE: starter quota
  - Paid: tiered by volume/features
  - Link: https://resend.com/pricing
- Mailgun
  - FREE: trial model
  - Paid: tiered and usage-based
  - Link: https://www.mailgun.com/pricing/

### Observability and incident response
- Sentry
  - FREE: developer plan
  - Paid: event-volume and feature tiers
  - Link: https://sentry.io/pricing/
- Grafana Cloud
  - FREE: free tier for metrics/logs/traces
  - Paid: usage-based and enterprise
  - Link: https://grafana.com/pricing/
- Datadog
  - FREE: trial model (time-limited)
  - Paid: product and host/ingest-based pricing
  - Link: https://www.datadoghq.com/pricing/

### Analytics and product telemetry
- PostHog
  - FREE: free tier with event limits
  - Paid: usage-based after limits
  - Link: https://posthog.com/pricing
- Mixpanel
  - FREE: starter event allowance
  - Paid: event and feature tiers
  - Link: https://mixpanel.com/pricing/

### Payments and marketplaces
- Stripe
  - FREE: no mandatory monthly platform fee in common standard model
  - Paid: transaction-based and add-on services
  - Link: https://stripe.com/pricing
- Adyen
  - FREE: no fixed starter subscription in common model
  - Paid: transaction and method-based fees
  - Link: https://www.adyen.com/pricing
- PayPal
  - FREE: no monthly fee in common checkout model
  - Paid: transaction and cross-border fees
  - Link: https://www.paypal.com/webapps/mpp/paypal-fees

### AI platforms and model APIs
- OpenAI API
  - FREE: no permanent free tier in standard production usage
  - Paid: token-based by model
  - Link: https://openai.com/api/pricing/
- Anthropic API
  - FREE: no permanent free tier in standard API usage
  - Paid: token-based by model
  - Link: https://www.anthropic.com/pricing
- Google Gemini API
  - FREE: some model tiers include free quotas
  - Paid: usage-based
  - Link: https://ai.google.dev/pricing
- Hugging Face
  - FREE: community inference/resources and limited free usage in multiple products
  - Paid: hosted inference/endpoints/spaces tiers
  - Link: https://huggingface.co/pricing

## 20. Security Controls Quick Map

- Account security: passkeys + MFA + brute force controls.
- API security: validation + authz + rate limit + audit logs.
- Data security: encryption + key management + access logging.
- Money movement: idempotency + reconciliation + fraud checks.
- Build security: SBOM + scans + signed artifacts.

## 21. Definition of Done for Any Major Feature

- Threat model updated.
- Security checks green or risk accepted with owner/expiry.
- Observability deployed (metrics/logs/traces).
- Backup and restore impacts tested.
- i18n and accessibility checks passed for user-facing changes.
- Documentation and runbooks updated.

## 22. Mandatory CI/CD Quality and Security Gates

Block merge if any fail:
- Lint/format checks.
- Unit/integration test thresholds.
- SAST and dependency vulnerability scan.
- Secret scan.
- IaC policy checks where applicable.
- Contract/API schema compatibility checks.

## 23. Release Readiness Gate (Production)

- Canary strategy and rollback plan documented.
- Alerting and SLO dashboards active.
- Incident on-call ownership confirmed.
- Data migration rollback tested.
- Payment/auth critical paths validated in staging.

## 24. Project Kickoff Blueprint (Copy for Every New Project)

Companion quick-start worksheet:
- PROJECT_KICKOFF_DECISION_WORKSHEET_2026.md

### A) Project profile
- Product type:
- Target platforms:
- Regions and languages:
- Data sensitivity class:
- Regulatory obligations:

### B) Architecture decisions
- Frontend stack:
- Backend stack:
- Identity provider:
- Data stores:
- Deployment model:

### C) Security decisions
- Authentication method:
- MFA policy:
- Authorization model:
- Encryption policy:
- Secrets management approach:

### D) Reliability decisions
- SLO targets:
- Backup strategy:
- RPO/RTO:
- Incident owner and escalation path:

### E) Go-to-market decisions
- Payment provider:
- Email/SMS provider:
- Telemetry stack:
- Free/paid product tiers:

### F) AI workflow decisions
- Approved AI tools:
- Human review requirements:
- CI gates and evidence required:
- Documentation update policy:

## 25. Downloaded Source Materials (Local + Links)

Freshness note:
- Keep these files for offline reference and historical comparison.
- Prefer section 26 links for canonical current guidance.

### Downloaded PDFs in HOW2/PDFs
- OWASP_Secure_Coding_Practices_v2.1.pdf
  - Source: https://owasp.org/www-project-secure-coding-practices-quick-reference-guide/assets/docs/OWASP_SCP_Quick_Reference_Guide_v21.pdf
  - Status: archived project output; use OWASP Developer Guide and Cheat Sheet Series as primary active sources
- OWASP_Top_10_2017_en.pdf
  - Source: https://owasp.org/www-pdf-archive/OWASP_Top_10-2017_%28en%29.pdf.pdf
  - Status: historical only; replace control mapping with OWASP Top 10:2025
- OWASP_ASVS_5.0.0_en.pdf
  - Source: https://github.com/OWASP/ASVS/raw/v5.0.0/5.0/OWASP_Application_Security_Verification_Standard_5.0.0_en.pdf
- OWASP_Go_SCP.pdf
  - Source: https://github.com/OWASP/Go-SCP/raw/master/dist/go-webapp-scp.pdf
- OWASP_MASVS.pdf
  - Source: https://github.com/OWASP/owasp-masvs/releases/latest/download/OWASP_MASVS.pdf
- NIST_SP_800_218_SSDF.pdf
  - Source: https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-218.pdf
- NIST_AI_RMF_1.0.pdf
  - Source: https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf
- NIST_SP_800_63B_Digital_Identity.pdf
  - Source: https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-63b.pdf
- NIST_Cybersecurity_Framework_2.0.pdf
  - Source: https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf
- arXiv_2604_07830_To_Copilot_and_Beyond.pdf
  - Source: https://arxiv.org/pdf/2604.07830.pdf
- arXiv_2507_22223_Secure_Coding_with_LLMs.pdf
  - Source: https://arxiv.org/pdf/2507.22223.pdf
- RFC_6749_OAuth_2_0.pdf
  - Source: https://www.rfc-editor.org/rfc/pdfrfc/rfc6749.txt.pdf
- RFC_7636_PKCE.pdf
  - Source: https://www.rfc-editor.org/rfc/pdfrfc/rfc7636.txt.pdf
- RFC_8252_OAuth_Native_Apps.pdf
  - Source: https://www.rfc-editor.org/rfc/pdfrfc/rfc8252.txt.pdf
- RFC_7519_JWT.pdf
  - Source: https://www.rfc-editor.org/rfc/pdfrfc/rfc7519.txt.pdf
- RFC_8446_TLS_1_3.pdf
  - Source: https://www.rfc-editor.org/rfc/pdfrfc/rfc8446.txt.pdf

### Known unresolved PDF in this session
- RFC_9106_Argon2.pdf failed from:
  - https://www.rfc-editor.org/rfc/pdfrfc/rfc9106.txt.pdf
- Canonical fallback sources:
  - https://www.rfc-editor.org/rfc/rfc9106
  - https://datatracker.ietf.org/doc/html/rfc9106

## 26. Extended Authoritative Source Links

### Security standards
- OWASP Developer Guide: https://owasp.org/www-project-developer-guide/
- OWASP ASVS project: https://owasp.org/www-project-application-security-verification-standard/
- OWASP Top 10 project: https://owasp.org/www-project-top-ten/
- OWASP Top 10:2025 release: https://owasp.org/Top10/
- OWASP Cheat Sheet Series: https://cheatsheetseries.owasp.org/
- NIST SSDF publication page: https://csrc.nist.gov/pubs/sp/800/218/final
- NIST 800-63B publication page: https://csrc.nist.gov/publications/detail/sp/800-63b/final
- NIST AI RMF resource center: https://www.nist.gov/itl/ai-risk-management-framework
- NIST CSF 2.0 resource page: https://www.nist.gov/cyberframework

### AI engineering references
- arXiv abstract 2604.07830: https://arxiv.org/abs/2604.07830
- arXiv abstract 2507.22223: https://arxiv.org/abs/2507.22223
- OpenTelemetry docs: https://opentelemetry.io/docs/

### i18n and localization
- ICU User Guide: https://unicode-org.github.io/icu/userguide/
- W3C Internationalization: https://www.w3.org/International/
- W3C Intl API guide index: https://www.w3.org/International/articles/intl/

### Identity and auth standards
- OpenID specs: https://openid.net/developers/specs/
- FIDO specs overview: https://fidoalliance.org/specifications-overview/
- WebAuthn standard: https://www.w3.org/TR/webauthn-3/
- OAuth2 RFC 6749: https://www.rfc-editor.org/rfc/rfc6749
- PKCE RFC 7636: https://www.rfc-editor.org/rfc/rfc7636
- OAuth native apps RFC 8252: https://www.rfc-editor.org/rfc/rfc8252

### Reliability and architecture
- SRE books: https://sre.google/books/
- Building Secure and Reliable Systems: https://google.github.io/building-secure-and-reliable-systems/raw/toc.html
- Twelve-Factor App: https://12factor.net/

### Runtime and framework recertification references
- Node.js release status: https://nodejs.org/en/about/previous-releases
- Python downloads and active versions: https://www.python.org/downloads/
- React docs: https://react.dev/
- Next.js docs: https://nextjs.org/docs
- FastAPI docs: https://fastapi.tiangolo.com/
- Go docs: https://go.dev/doc/
- PostgreSQL current docs: https://www.postgresql.org/docs/current/
- Kubernetes docs: https://kubernetes.io/docs/home/

### Pricing references
- Supabase pricing: https://supabase.com/pricing
- Firebase pricing: https://firebase.google.com/pricing
- Cloudflare Workers pricing: https://workers.cloudflare.com/pricing
- Vercel pricing: https://vercel.com/pricing
- Twilio pricing: https://www.twilio.com/en-us/pricing
- Stripe pricing: https://stripe.com/pricing
- Clerk pricing: https://clerk.com/pricing
- Auth0 pricing: https://auth0.com/pricing
- Neon pricing: https://neon.tech/pricing
- PlanetScale pricing: https://planetscale.com/pricing
- MongoDB pricing: https://www.mongodb.com/pricing
- Redis pricing: https://redis.io/pricing/
- Sentry pricing: https://sentry.io/pricing/
- Grafana pricing: https://grafana.com/pricing/
- Datadog pricing: https://www.datadoghq.com/pricing/
- PostHog pricing: https://posthog.com/pricing
- OpenAI API pricing: https://openai.com/api/pricing/
- Anthropic pricing: https://www.anthropic.com/pricing
- Gemini API pricing: https://ai.google.dev/pricing
- Hugging Face pricing: https://huggingface.co/pricing

## 27. Session Input Links (Captured)

- Google query 1: https://www.google.com/search?q=golden+rulebook+of+coding+2026
- Google query 2: https://www.google.com/search?q=Best+coding+practices+like+i18n%2C+modern+IT+security+techniques%2C+AI+assisted+web+and+app+creation+2026
- Seed conversation: https://chatgpt.com/share/6a0081df-b66c-8328-8f60-d520be5b2fc1

## 28. Maintenance Rule for This Master File

At every new project kickoff:
- Re-open this file first.
- Re-run section 0 protocol.
- Re-check pricing/source URLs in section 19 and 26.
- Append new lessons, incidents, and better patterns.

## 29. Latest-Validation Ledger (2026-05-10)

Validated current primary guidance:
- OWASP Top 10 current line: 2025
- OWASP ASVS current stable line: 5.0.0
- OWASP SCP quick-reference project: archived (migrated guidance)
- NIST SSDF: SP 800-218 v1.1
- NIST CSF: 2.0
- NIST AI RMF: 1.0 publication family active via NIST AI RMF pages
- Node.js production recommendation: use Active LTS or Maintenance LTS lines
- Python active release matrix available on python.org downloads/devguide

Known fetch constraints in this environment:
- Some RFC and W3C pages return HTTP 403 or extraction failures through automated fetch tools.
- Canonical source links are still included and should be opened directly in browser when needed.

This file is the baseline operating handbook across projects.
