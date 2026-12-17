# Project Kickoff Decision Worksheet (2026)

Version: 1.0
Last updated: 2026-05-10
Purpose: Fill this in at the start of every project to lock in stack, security, reliability, and cost decisions quickly.
Estimated completion time: 5 to 10 minutes

## 1. Project Profile

- Project name:
- Owner:
- Product type: web app / mobile app / game / internal tool / API platform / hybrid
- Target regions:
- Primary languages/locales:
- Regulated data: none / low / moderate / high
- Data classes used: public / internal / confidential / restricted
- Launch target date:

## 2. Goal and Constraints Snapshot

- Top 3 business outcomes:
- Top 3 technical constraints:
- Team size now:
- Expected users in 3 months:
- Expected users in 12 months:
- Budget model: free-tier first / fixed monthly / usage-based / enterprise contract

## 3. Workload Pattern (Choose One Primary)

- CRUD-heavy business workflows
- Realtime collaboration
- Competitive multiplayer/realtime game state
- AI-heavy generation/inference workflows
- Event-driven pipeline/automation

Why this choice:

## 4. Architecture Track Selector

Choose one track and keep deviations explicit.

- Track A: Startup speed (free-tier friendly)
  - Default: Next.js + TypeScript, Node.js or FastAPI, Supabase/Firebase, Vercel/Cloudflare
- Track B: Compliance-heavy enterprise
  - Default: Go/.NET/Java services, strict IAM, private networking, policy-as-code, SIEM
- Track C: Game plus service hybrid
  - Default: Unity/Unreal client, authoritative backend, separate auth/economy/payments services

Selected track:
Reason:

## 5. Stack and Platform Decisions

### Frontend
- Choice:
- Alternative rejected:
- Rejection reason:

### Backend
- Choice:
- API style: REST / GraphQL / gRPC / mixed
- Alternative rejected:
- Rejection reason:

### Data layer
- Primary DB:
- Cache/message queue:
- Object storage:

### Hosting/runtime
- Compute platform:
- Region strategy:
- CDN/edge:

## 6. Identity and Access Decisions

- Primary auth: passkeys / passwordless email / password + MFA / federated SSO
- Identity provider:
- MFA policy:
- Authorization model: RBAC / ABAC / hybrid
- Tenant isolation model: shared schema / per-tenant schema / per-tenant DB
- Session/token strategy:

## 7. Security Baseline (Mandatory)

Mark each as yes/no and add owner if no.

- Input validation at all trust boundaries:
- TLS 1.3 enforced in transit:
- Encryption at rest with KMS-managed keys:
- Secret management (no secrets in repo/client):
- Dependency and container scanning in CI:
- SBOM generation for releases:
- Signed artifacts/provenance:
- Audit logging for privileged actions:

Security owner:

## 8. Reliability and Operations Baseline

- SLO targets (availability, latency):
- RPO target:
- RTO target:
- Backup schedule:
- Restore drill cadence:
- Incident owner/on-call rotation:

## 9. Internationalization and Accessibility Baseline

- ICU MessageFormat enabled:
- RTL support required:
- Locale fallback strategy:
- Accessibility target: WCAG level
- Languages included in MVP:

## 10. Payments and Communications

- Payments provider:
- Marketplace split payments needed: yes/no
- Email provider:
- SMS/OTP provider:
- Abuse/rate-limit controls defined: yes/no

## 11. AI Usage Governance

- Approved AI coding tools:
- Human review required for security/auth/payment code: yes/no
- Prompt data policy (no secrets/PII): yes/no
- AI-generated code provenance noted in PRs: yes/no

## 12. CI/CD Gate Checklist (Must be enabled)

- Lint/format checks:
- Unit tests:
- Integration tests:
- Secret scan:
- SAST/dependency scan:
- IaC policy checks:
- Contract/schema compatibility checks:

## 13. Cost Plan (Free Tier to Scale Path)

### MVP phase
- Services expected to stay in free tier:
- Hard monthly budget cap:

### Growth phase
- First paid services likely needed:
- Trigger metrics for upgrade:
- Approximate monthly budget at growth stage:

## 14. Decision Confidence Score

Give each area a score from 1 to 5 and compute total.

- Product scope clarity:
- Architecture fit:
- Security readiness:
- Reliability readiness:
- Cost predictability:
- Team execution readiness:

Total score (out of 30):

Interpretation:
- 26 to 30: Ready for implementation
- 20 to 25: Proceed with explicit risk register
- Below 20: Rework architecture/security/cost assumptions before build

## 15. Risks and Mitigations

List top 5 risks.

1. Risk:
   - Impact:
   - Mitigation:
   - Owner:
2. Risk:
   - Impact:
   - Mitigation:
   - Owner:
3. Risk:
   - Impact:
   - Mitigation:
   - Owner:
4. Risk:
   - Impact:
   - Mitigation:
   - Owner:
5. Risk:
   - Impact:
   - Mitigation:
   - Owner:

## 16. Final Sign-off

- Architecture lead:
- Security lead:
- Product owner:
- Date:
- Approved to start build: yes/no

## 17. Quick Defaults Cheat Sheet

Use these defaults when decisions are unclear and risk is moderate.

- Web app default:
  - Next.js + TypeScript, Postgres, Redis, object storage, OIDC/passkeys, OpenTelemetry
- API default:
  - REST with OpenAPI, strict request schema validation, idempotency on write endpoints
- Security default:
  - Least privilege, short-lived tokens, KMS encryption, mandatory secret scanning
- Reliability default:
  - SLOs, alerting on burn rate, automated backups, quarterly restore drills
- Cost default:
  - Start free tier, set usage alerts from day 1, define upgrade triggers before launch

Companion docs:
- MASTER_FROM_0_TO_HERO_UNIVERSAL_KB_2026.md
- Sources/SOURCE_CATALOG.md
