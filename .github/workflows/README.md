# Continuous Integration

## Current Workflow

The ci.yml workflow defines automated checks for the
existing React and Vite web prototype.

## Triggers

- Pushes to main.
- Pull requests targeting main.
- Manual workflow execution.

## Checks

- Clean dependency installation.
- ESLint verification.
- Production build.
- Dependency vulnerability audit.

## Limitations

This workflow does not establish production security,
assessment accuracy or browser regression coverage.

GitHub Actions execution must be verified after pushing
the workflow to the remote repository.

## Future Work

- FastAPI tests.
- Flutter analysis and tests.
- Next.js tests.
- Playwright browser tests.
- Secret scanning.
- Integration testing.
- Security and policy validation.
