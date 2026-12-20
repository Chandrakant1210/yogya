# Contributing to Yogya

## Development Principles

Yogya is an AI-assisted, evidence-centric RPL assessment
platform with human-controlled certification.

All contributors must distinguish implemented functionality,
simulated prototype features and planned production services.

## Branching Strategy

- main: Reviewed stable changes.
- feature/*: New functionality.
- fix/*: Bug fixes.
- docs/*: Documentation.
- refactor/*: Architecture improvements.
- test/*: Testing improvements.

The backup/react-prototype branch and v0.1.0-prototype tag
preserve the original prototype.

## Development Workflow

1. Update your local main branch.
2. Create a focused development branch.
3. Implement and test your changes.
4. Run lint and build checks.
5. Commit with a descriptive message.
6. Push your development branch.
7. Open a pull request.
8. Obtain review before merging.

## Local Setup

Run from the repository root:

    npm run setup
    npm run dev

## Required Checks

    npm run lint
    npm run build

Perform browser regression testing when changing UI workflows.

## Commit Message Convention

- feat: New functionality.
- fix: Bug fixes.
- docs: Documentation.
- refactor: Code restructuring.
- test: Testing changes.
- chore: Maintenance.
- ci: Continuous integration changes.

## Assessment Requirements

- AI must never certify workers.
- AI must never override assessors.
- Official occupational criteria must be verified.
- Blind-first scoring must be preserved.
- Score revisions must include justification.
- Mandatory safety failures must block certification.
- Simulated functionality must be clearly labelled.
- Unmeasured accuracy claims are prohibited.

## Security Requirements

Never commit credentials, secrets, personal worker information
or actual assessment evidence.

Use synthetic data for development and testing.

## Code Review

Reviewers should verify correctness, security, documentation,
assessment integrity and implementation status.

Production assessment policy changes require approval
from the relevant assessment authority.
