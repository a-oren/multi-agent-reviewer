REPO_GUIDELINES = """  
# Trustify Engineering Guidelines  
  
## Code Style & Quality  
  
### Logging and Tracing Rules  
- **NO panics or println** during normal runtime (exceptions: startup or CLI tools only)  
- Log messages are for operators/developers, NOT end users  
- End-user errors/warnings must be returned via API responses, not logs  
- Logging levels:  
  - `error`: Critical failures, application will likely exit  
  - `warning`: Serious issues but application continues  
  - `info`: Noteworthy for operators (production default: warning)  
  - `debug`: For developers  
  - `trace`: Most detailed information  
  
### Instrumentation Guidelines  
- Apply `#[instrument]` only to time-consuming or complex functions  
- Skip large fields: `#[instrument(skip(self, large_arg))]`  
- Add return values if relevant: `#[instrument(ret)]`  
- For large return values: `#[instrument(err(level=tracing::Level::INFO))]`  
  
### Pre-commit Requirements  
- Run `cargo xtask precommit` before committing  
- Ensures OpenAPI specs are up-to-date  
- Runs linting and format checks  
- Format check: `cargo fmt --check`  
  
## Repository Architecture & File Organization  
  
### Architecture Pattern  
- Trustify follows a **modulith architecture** (not microservices)  
- Single deployable binary with logical module separation  
- All modules defined in root `Cargo.toml` workspace  
  
### Core Source Directories  
  
#### `common/`  
- Shared model-like bits used across multiple contexts  
- Cross-cutting concerns and utilities  
  
#### `entity/`  
- Database entity models implemented via SeaORM  
- ORM layer for PostgreSQL  
  
#### `migration/`  
- SeaORM migrations for database DDL  
- Schema version control  
  
#### `modules/`  
- Primary application behavior and business logic  
- Domain-specific functionality organized by subdirectory:  
  - `modules/fundamental/` - Core SBOM and advisory management  
  - `modules/analysis/` - Component relationship analysis  
  - `modules/ingestor/` - Document parsing and ingestion  
  - `modules/importer/` - Automated data collection  
  - `modules/storage/` - Document storage backend  
  - `modules/ui/` - Web interface  
  - `modules/graphql/` - GraphQL API layer  
  - `modules/user/` - User management  
  
#### `server/`  
- REST API server implementation  
- Actix Web framework configuration  
- API endpoint routing  
  
#### `trustd/`  
- Server CLI tool binary  
- Main application entry point  
  
### Supporting Directories  
  
#### `etc/test-data/`  
- Arbitrary test data used for unit tests  
- Sample SBOMs and advisories for testing  
  
#### `etc/datasets/`  
- Integrated data bundles that demonstrate app features  
- Production-like test datasets  
  
#### `etc/deploy/`  
- Deployment-related files (compose configurations, etc.)  
- Infrastructure as code  
  
#### `docs/adrs/`  
- Architecture Decision Records (ADRs)  
- Design decision documentation  
  
## Branch Strategy  
  
### Branch Types  
- `main` - Primary development branch  
- `release/<stream>` - Release maintenance branches (e.g., `release/0.3.z`)  
  
### Branch Rules  
- All changes require PR review before merging  
- Changes backported to release branches as needed  
- Avoid merging other PRs during active release preparation  
  
## Release Process  
  
### Version Management  
- Cargo versions MUST match release tags (CI enforces this)  
- Currently in `0.x` versions - semver not strictly followed  
- Pre-release modifiers:  
  - `alpha` - Any pre-release  
  - `rc` - Release candidates  
  
### Commit Requirements  
- Sign all commits: `git commit -S`  
- Sign all tags: `git tag -S`  
- Commit message format: `chore: prepare release X.Y.Z`  
  
### Release Workflow  
1. Prepare release on `main` branch  
2. Align cargo versions with release tag  
3. Update dependencies: `cargo update`  
4. Run pre-commit checks: `cargo xtask precommit`  
5. Create PR and get review  
6. Cherry-pick to release branch  
7. Create signed tag: `git tag -S vX.Y.Z`  
8. Push tag to trigger CI release workflow  
  
### CI/CD  
- Triggered on push to `main` and `release/**` branches  
- Triggered on pull requests to these branches  
- Release triggered by tags matching `v[0-9]+.[0-9]+.[0-9]+*`  
- OpenAPI spec auto-synced to trustify-ui repo on changes  
  
## Observability  
  
### Telemetry Configuration  
- Traces and metrics are optional, enabled via CLI flags  
- Requires OpenTelemetry Collector endpoint when enabled  
- Environment variables:  
  - `OTEL_BSP_MAX_EXPORT_BATCH_SIZE` - Max spans per batch  
  - `OTEL_TRACES_SAMPLER` - Sampling strategy  
  - `OTEL_TRACES_SAMPLER_ARG` - Sampling probability  
  - `OTEL_METRIC_EXPORT_INTERVAL` - Metrics export interval (default: 60s)  
  
## Development Tools  
- Rust toolchain required  
- `cargo release` for version management  
- `cargo xtask` for pre-commit checks  
- Git with signing capability  
"""

