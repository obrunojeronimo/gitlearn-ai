# Security policy

## Reporting a vulnerability

Please report security issues privately to the repository owner through GitHub's private vulnerability reporting feature, when enabled. Do not include credentials in public issues. If private reporting is unavailable, contact the owner through the email listed on the GitHub profile.

## Supported release

The latest release line, `1.x`, is intended to receive security fixes.

## Security design

- `GITHUB_TOKEN` is optional and is sent only to `api.github.com` by the GitHub client. Redirects are disabled.
- External repository text is treated as plain text, bounded before processing, and never rendered as HTML or executed.
- Search inputs and repository identifiers are validated; API timeouts, query length, result count, and README size are bounded.
- Local credentials, caches, model files, and generated data are excluded by `.gitignore`.
