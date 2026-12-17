# Branch Protection Setup for neuralese

## Repository Type
This is a **personal repository** (owned by `ezixen`), not an organization repository. Some branch protection features (user/team restrictions) are only available for organization repositories.

## Required Branch Protection Settings for `master` Branch

Configure these manually in GitHub: **Settings → Branches → Branch protection rules → Add rule**

### Branch name pattern
```
master
```

### Protect matching branches
✅ **Require a pull request before merging**
- ✅ Require approvals: **1**
- ✅ Dismiss stale pull request approvals when new commits are pushed
- ❌ Require review from code owners (not needed for personal repo)

### Require status checks to pass before merging
- ✅ Require status checks to pass before merging
- ✅ Require branches to be up to date before merging
- Status checks: (add your CI checks here when available)

### Additional settings
- ✅ **Require conversation resolution before merging**
- ✅ **Require signed commits** (optional but recommended)
- ✅ **Require linear history** (optional but recommended)
- ❌ **Require signed commits** (optional)
- ❌ **Require linear history** (optional)

### Do NOT enable (not available for personal repos)
- ❌ **Restrict who can push to matching branches** (only for org repos)
- ❌ **Restrict who can dismiss pull request reviews** (only for org repos)

### Additional Repository Settings

#### General Settings (Settings → General)
- ✅ **Issues** enabled
- ✅ **Projects** enabled  
- ✅ **Wiki** enabled
- ✅ **Discussions** enabled (recommended)
- ❌ **Projects (classic)** - disable if not used

#### Security & Analysis (Settings → Security & analysis)
- ✅ **Dependency graph** enabled
- ✅ **Dependabot alerts** enabled
- ✅ **Dependabot security updates** enabled
- ✅ **Secret scanning** enabled
- ✅ **Secret scanning push protection** enabled

#### Code Security (Settings → Code security)
- ✅ **Code scanning** enabled (when CI is set up)
- ✅ **Secret scanning** enabled

#### Collaborators (Settings → Collaborators)
- Add `danielvarga` with **Write** access (already invited)

#### Branch Protection Rules Summary

| Setting | Value |
|---------|-------|
| Branch pattern | `master` |
| Require PR before merge | ✅ Yes |
| Required approvals | 1 |
| Dismiss stale reviews | ✅ Yes |
| Require status checks | ✅ Yes |
| Require branches up to date | ✅ Yes |
| Require conversation resolution | ✅ Yes |
| Require signed commits | Optional |
| Require linear history | Optional |
| Allow force pushes | ❌ No |
| Allow deletions | ❌ No |
| Restrict pushes | N/A (personal repo) |

## Manual Setup Instructions

1. Go to: `https://github.com/ezixen/neuralese/settings/branches`
2. Click **"Add branch protection rule"**
3. Enter branch pattern: `master`
4. Configure as per the table above
4. Click **"Create"**

## Verification

After setup, verify:
1. Try to push directly to `master` → should be rejected
2. Create a PR → should require 1 approval
5. Push to PR branch → should require status checks (when CI is added)
6. Try to force push → should be rejected
6. Try to delete branch → should be rejected

## Future Enhancements (When CI is Added)

Add these status checks when CI pipeline is configured:
- `ci/test` - Unit and integration tests
- `ci/lint` - Code style and linting
- `ci/typecheck` - Type checking
- `ci/security` - Security scanning

---

*Last updated: 2026-12-17*
*Repository: https://github.com/ezixen/neuralese*