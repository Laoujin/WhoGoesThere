# Pyramid numbers: Anvil (BackOffice)

Measured 2026-12-05 on BackOffice `main` @ `4161fbbe`.

## Tests per level

| Level       | Suite                       | Tests | Kind                                             |
|-------------|-----------------------------|------:|--------------------------------------------------|
| E2E         | Playwright `frontend/e2e`   |     4 | Login, config and startup failure only           |
| Integration | `Api.Tests`                 |   542 | WebApplicationFactory + Testcontainers Postgres  |
| Integration | `Data.Tests`                |   103 | Testcontainers Postgres                          |
| Integration | `Mcp.Tests`                 |    71 | Hosted MCP server                                |
| Integration | `ImportTools.Tests`         |    20 | Testcontainers Postgres                          |
| Unit        | `Application.Tests`         | 4,827 | 168 files use EF InMemory ("sociable" unit)      |
| Unit        | `SharedKernel.Tests`        |     2 |                                                  |
| Unit        | frontend vitest             | 3,243 | 1,119 suites                                     |
| Unit        | extension `bun test`        |   158 |                                                  |
| (none)      | `ArchUnit.Tests`            |     5 | Architecture rules, not a pyramid level          |

| Level       | Backend + frontend | Backend only |
|-------------|-------------------:|-------------:|
| E2E         |                  4 |            4 |
| Integration |                736 |          736 |
| Unit        |              8,230 |        4,829 |

Counts: `dotnet test <project> --list-tests`, `vitest run --reporter=json`, `bun test`.
All green after BackOffice `39da8904` and a fresh `bun install` in `frontend` and `extension`.

## Mutation run

Driver: `mutation/run.sh` (resumable per chunk); partial results: `python3 mutation/merge.py mutation/out`.

- Mutate: `backend/Itenium.BackOffice.Application/Matching` (1,771 LOC).
- Covered by 71 `Application.Tests` files and 5 `Api.Tests` files.
- Same mutants, two runs: `Application.Tests` only (unit), `Api.Tests` only (integration).
- E2E kills 0 by construction: the 4 Playwright tests never reach Matching.

### Backend results: `Matching`, 411 mutants

| Level       | Tests | Killed | Survived | No coverage | Score | Score on covered code |
|-------------|------:|-------:|---------:|------------:|------:|----------------------:|
| E2E         |     4 |      0 |        - |         411 |    0% |                     - |
| Integration |   542 |     40 |       72 |         299 |  9.7% |                 35.7% |
| Unit        | 4,827 |    241 |       84 |          86 | 58.6% |                 74.2% |

Test counts are whole-project; the mutants cover `Matching` only, so kills per test are not comparable.
Integration tests swap the Claude CLI and scorers for fakes, hence the no-coverage share.
