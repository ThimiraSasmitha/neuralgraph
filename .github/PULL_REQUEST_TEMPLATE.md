## Summary

Describe what this pull request changes and why.

## Type of Change

- [ ] Feature
- [ ] Bug fix
- [ ] Documentation
- [ ] Configuration / infrastructure
- [ ] Refactor / chore

## Shared Contract Checklist

- [ ] No unintended changes to shared API contract (`POST /api/nodes`, `GET /api/graph`, `POST /api/edges` on `http://localhost:8080`).
- [ ] Database schema remains compatible with `nodes` and `edges` tables (or migration + docs updated).
- [ ] If API or config changed, `docs/api/openapi.yaml`, `config/*.toml`, and `.env.example` are updated.

## Verification

- [ ] `cargo fmt --all -- --check`
- [ ] `cargo clippy --workspace --all-targets`
- [ ] `cargo test --workspace`
- [ ] Verified locally (describe commands or manual steps below)

## Related Issues

Closes #
