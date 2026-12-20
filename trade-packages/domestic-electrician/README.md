# Domestic Electrician Trade Package

Version: 0.1.0

Status: Draft, demonstration only.

## Purpose

Configuration-driven skill assessment for Yogya.

AI assists evidence review. Human assessors control assessment
decisions and certification.

## Structure

- config/: Qualification, evidence, rubric and safety configuration.
- historical/: Historical NOS and PC reference indexes.
- schemas/: Draft trade JSON Schema.
- references/: Local source documents and integrity checksums.
- tests/: Automated validation and safety tests.
- validate.py: Draft configuration validator and demo safety evaluator.

## Historical Research

Six historical NOS and 126 PC references have been indexed.
Thirteen criteria were flagged by automated quality screening.

Manual content verification and marks verification remain pending.

Historical standards are not enabled for operational assessment.

See docs/research/domestic-electrician-qualification.md.

## Demonstration Configuration

Four illustrative evidence requirements and four illustrative
rubrics are provided.

Demo identifiers are project-defined, not official occupational codes.

No official performance criterion mappings or passing thresholds
have been activated.

The safety evaluator blocks missing, pending, failed, unknown
and insufficient safety states.

Satisfied safety states only return a demo safety result.
They do not authorise certification.

## Run Validation

From the repository root:

    python -m pip install -r trade-packages/domestic-electrician/requirements.txt
    python trade-packages/domestic-electrician/validate.py
    python -m unittest discover -s trade-packages/domestic-electrician/tests -v

## Production Blockers

- Latest qualification pack and RPL eligibility verification.
- Current NOS and performance criteria verification.
- Manual historical extraction review.
- Expert-approved evidence requirements and rubrics.
- Authority-approved mandatory safety criteria and outcome policies.
- Document redistribution permissions.
- Backend integration and runtime enforcement.
- Security and privacy review.

## Limitations

The package is a draft configuration foundation.

The JSON Schema covers the trade manifest. Additional semantic
checks cover selected related configuration fields.

The validator is not an authorisation service or certification engine.

Offline storage, evidence capture, AI inference, assessor workflow
and persistent audit logging are not implemented by this package.

SHA-256 establishes integrity against a recorded hash,
not evidence authenticity.

Official certification remains disabled.
