# GitHub settings (what the repository cannot enforce itself)

Workflow-level hygiene lives in the repository: every action is pinned by commit SHA, `permissions` default to
`contents: read`, `packages: write`, `id-token: write` and `attestations: write` are granted only to the publish job,
and secrets are used only in manually dispatched workflows (never on `pull_request` from forks). The settings below
are changed in the GitHub UI by an organization owner.

## Organization `302-digital`

- Require two-factor authentication: Settings → Authentication security.
- Base permissions for members: `No permission` or `Read` (Settings → Member privileges).
- Disable creating repositories for members unless needed; no outside collaborators with write.
- Allow Actions only from this organization and from verified creators, or from an explicit allow list;
  require full-length commit SHA pinning (Settings → Actions → General → Policies).
- Workflow permissions default: `Read repository contents and packages permissions`;
  leave "Allow GitHub Actions to create and approve pull requests" off.
- Fork pull request workflows: require approval for all outside collaborators.
- Enable for new repositories: Dependabot alerts, secret scanning with push protection, private vulnerability reporting.

## Repository `secured-runtime`

- Import the ruleset from `.github/rulesets/main.json` (Settings → Rules → Rulesets → New ruleset → Import a ruleset).
  It forbids deleting and force-pushing `main`, requires a linear history and the CI checks; repository admins can bypass
  while there is a single maintainer. When a second reviewer appears, add a `pull_request` rule with one required approval.
- Packages: for every package under `secured-runtime/*` open Package settings → Manage Actions access and make sure the
  repository has `Write` role. A package created by hand (or by another account) is not linked and gets
  `DENIED` on publish; this is how the empty `nginx` package appeared.
- Add `DHI_USER` and `DHI_TOKEN` only as repository secrets, with a read-only Docker Hub token, and rotate it.
