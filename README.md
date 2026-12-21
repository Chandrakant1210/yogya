# Yogya

### AI-Assisted Skill Assessment Platform for Recognition of Prior Learning (RPL)

![Status](https://img.shields.io/badge/Status-Prototype-orange)
![React](https://img.shields.io/badge/React-19-blue)
![Vite](https://img.shields.io/badge/Vite-8-purple)
![Architecture](https://img.shields.io/badge/Architecture-Monorepo-teal)
![Assessment](https://img.shields.io/badge/Assessment-Human_Controlled-green)

> AI-assisted, evidence-centric assessment with human-controlled certification.

---

## Table of Contents

- Project Overview
- Problem Statement
- Proposed Solution
- Core Features
- Assessment Workflow
- System Architecture
- Technology Stack
- Repository Structure
- Implementation Status
- Getting Started
- AI Capabilities and Boundaries
- Offline-First Architecture
- Evidence Integrity
- Safety and Certification
- Security and Privacy
- Evaluation Strategy
- Development Roadmap
- Git Workflow
- Verification Requirements

---

## 1. Project Overview

Yogya is an AI-assisted, offline-first skill assessment platform
being developed for Recognition of Prior Learning (RPL).

The platform aims to help experienced workers demonstrate their
practical skills through structured assessments, digital evidence
and transparent human-led evaluation.

Yogya is designed to support multiple occupational trades through
configurable assessment packages.

| Project Information | Details |
|---|---|
| Project Name | Yogya |
| Problem Statement | 26242 |
| Domain | Skill Development and Assessment |
| First Pilot Trade | Domestic Electrician |
| Current Stage | Web Prototype |
| Architecture | Offline-First Modular Monorepo |
| Assessment Approach | Human-Controlled, AI-Assisted |

### Prototype Notice

The current application is a demonstration prototype.
AI assistance, evidence capture, evidence verification and
synchronization are simulated.

No official certification is issued.

---

## 2. Problem Statement

Many experienced workers possess valuable practical skills
but lack formal qualifications or recognized certification.

Existing assessment processes may face challenges such as:

- Inconsistent assessment practices.
- Limited evidence traceability.
- Language and literacy barriers.
- Unreliable internet connectivity.
- Manual documentation.
- Administrative workload.
- Difficulty scaling assessments across occupational trades.

---

## 3. Proposed Solution

Yogya proposes an evidence-centric digital assessment system
that combines structured practical assessments, offline-first
technology and AI-assisted human evaluation.

The platform is designed to:

- Improve assessment transparency.
- Support multilingual worker interaction.
- Enable assessments in low-connectivity environments.
- Maintain traceable evidence records.
- Reduce repetitive administrative work.
- Assist assessors without replacing their judgment.
- Enforce mandatory safety requirements.
- Support multiple trades through configuration.

---

## 4. Core Features

The following features describe the proposed platform.
Their current implementation status is documented separately.

### Worker Application

- Multilingual onboarding.
- Informed consent.
- Voice and typed skill declaration.
- Qualification recommendations.
- Practical assessment planning.
- In-app evidence capture.
- Encrypted offline storage.
- Resumable synchronization.
- Competency profile.

### Assessor Portal

- Assessment review queue.
- Structured evidence review.
- Blind-first rubric scoring.
- AI-generated evidence hints.
- Score revision with justification.
- Mandatory safety gates.
- Consistency analysis.
- Assessment history.
- Human-controlled sign-off.

### AI Assistance

- Speech recognition.
- Structured information extraction.
- Qualification retrieval and reranking.
- Evidence quality analysis.
- Visible PPE and tool detection.
- Duplicate evidence detection.
- Scoring inconsistency detection.
- Competency profile drafting.

---

## 5. Assessment Workflow

```mermaid
flowchart TD
    A[Worker Declaration] --> B[QP and NOS Recommendations]
    B --> C[Human Qualification Confirmation]
    C --> D[Assessment Planning]
    D --> E[Practical Assessment]
    E --> F[Evidence Capture]
    F --> G[Evidence Quality and Integrity Checks]
    G --> H[Blind-First Assessor Scoring]
    H --> I[AI Evidence Hints]
    I --> J[Assessor Review with Justification]
    J --> K[Consistency Analysis]
    K --> L[Mandatory Safety Gate]
    L --> M[Competency Profile]
    M --> N[Human Assessor Sign-Off]
```

This diagram represents the proposed production workflow.

### Evidence Traceability

```text
Qualification Pack (QP)
        |
National Occupational Standard (NOS)
        |
Performance Criterion
        |
Required Evidence
        |
Captured Evidence
        |
Assessor Rubric Score
        |
Competency Profile
        |
Human Sign-Off
```

Official occupational standards and assessment criteria
require verification by qualified trade experts.

---

## 6. Proposed System Architecture

```mermaid
flowchart TB
    W[Flutter Worker Application]
    A[Next.js Assessor Portal]

    W --> O[Encrypted Local Storage and Outbox]
    O -->|Resumable Synchronization| API[FastAPI Backend]
    A --> API

    API --> AUTH[Identity and Authorization]
    API --> DB[PostgreSQL and pgvector]
    API --> ES[Evidence Storage]
    API --> AI[AI Assistance Modules]
    API --> PE[Policy and Safety Engine]
    API --> AUDIT[Audit Trail]

    AI --> ASR[Speech Recognition]
    AI --> RET[Hybrid Qualification Retrieval]
    AI --> CV[Evidence Quality Analysis]
    AI --> CON[Consistency Analysis]
```

The architecture represents the target production system,
not the currently deployed prototype.

---

## 7. Technology Stack

| Component | Current | Proposed Production |
|---|---|---|
| Web Prototype | React, JavaScript, Vite | Retained as reference |
| Worker App | Simulated Web UI | Flutter, Dart |
| Assessor Portal | React | Next.js, TypeScript |
| Styling | Tailwind CSS | Tailwind CSS |
| Backend | Not implemented | FastAPI |
| Data Validation | Not implemented | Pydantic v2 |
| ORM | Not implemented | SQLAlchemy 2 |
| Database Migrations | Not implemented | Alembic |
| Database | Not implemented | PostgreSQL |
| Vector Retrieval | Not implemented | pgvector |
| Offline Storage | Not implemented | SQLite, SQLCipher |
| Authentication | Not implemented | Keycloak, OIDC |
| Authorization | Not implemented | RBAC, Open Policy Agent |
| Evidence Storage | Not implemented | S3-compatible storage |
| Synchronization | Simulated | Outbox, tus |
| Speech Recognition | Simulated | Benchmarked Indic ASR |
| Embeddings | Not implemented | BGE-M3-class models |
| Qualification Retrieval | Simulated | BM25, Vector Search, Reranker |
| Computer Vision | Simulated | OpenCV, evaluated detectors |
| Model Inference | Not implemented | ONNX Runtime, TFLite |
| Workflow Management | Not implemented | Temporal |
| Model Management | Not implemented | MLflow, DVC |
| Monitoring | Not implemented | Prometheus, Grafana |
| Observability | Not implemented | OpenTelemetry |
| Deployment | Local Prototype | Docker, later k3s and Helm |

Production technology choices remain subject to benchmarking,
licensing checks and infrastructure requirements.

---

## 8. Repository Structure

```text
yogya/
├── apps/
│   ├── web-prototype/
│   │   ├── src/
│   │   ├── public/
│   │   ├── package.json
│   │   └── package-lock.json
│   ├── worker-mobile/
│   └── assessor-portal/
├── backend/
├── ai/
├── trade-packages/
├── infrastructure/
├── tests/
├── docs/
│   └── design/
├── .github/
│   └── workflows/
├── .editorconfig
├── .gitattributes
├── .gitignore
├── package.json
└── README.md
```

### Module Responsibilities

| Directory | Responsibility |
|---|---|
| apps/web-prototype | Existing React demonstration |
| apps/worker-mobile | Planned Flutter worker application |
| apps/assessor-portal | Planned production assessor portal |
| backend | Planned APIs and business logic |
| ai | Planned AI assistance services |
| trade-packages | Versioned occupational configurations |
| infrastructure | Deployment and monitoring |
| tests | Integration and system testing |
| docs | Architecture and project documentation |
| docs/design | Preserved UI design reference |
| .github/workflows | Configured CI; remote execution pending |

Except for the existing web prototype, the production
module directories currently contain documentation scaffolding.

---

## 9. Current Implementation Status

### Web Prototype

| Feature | Status |
|---|---|
| React and Vite application | Implemented |
| Worker and assessor role switching | Implemented in prototype |
| Language selection | Implemented in prototype |
| Sample consent interaction | Implemented in prototype |
| Voice declaration | Simulated |
| Speech transcription | Simulated |
| Qualification recommendations | Simulated |
| Practical assessment planning | Illustrative |
| Evidence capture | Simulated |
| Evidence quality indicators | Simulated |
| Network status switching | Simulated |
| Synchronization | Simulated |
| Assessor review queue | Implemented in prototype |
| Blind-first scoring | Implemented in prototype |
| AI evidence hints | Simulated |
| Score revision with justification | Implemented in prototype |
| Mandatory safety interaction | Illustrative |
| Assessment completion records | Session-only |
| Official certification | Not implemented |

### Production Services

| Component | Status |
|---|---|
| FastAPI backend | Planned |
| PostgreSQL database | Planned |
| Flutter application | Planned |
| Next.js assessor portal | Planned |
| Real authentication | Planned |
| Encrypted offline storage | Planned |
| Resumable evidence uploads | Planned |
| Actual AI inference | Planned |
| Evidence hashing | Planned |
| Signed capture manifests | Planned |
| Tamper-evident audit trail | Planned |
| Production safety policy engine | Planned |
| Automated end-to-end testing | Planned |
| Production deployment | Planned |

### Verified Foundation Checks

- Clean dependency installation: Passed.
- ESLint verification: Passed.
- Production build: Passed.
- Root development commands: Passed.
- Development server startup: Passed.
- npm audit: Zero reported vulnerabilities at verification.
- Full post-relocation browser regression: Pending.

These checks do not establish production readiness
or validated assessment accuracy.

---

## 10. Getting Started

### Prerequisites

The prototype has been tested using:

- Node.js v24.15.0
- npm v12.0.2
- Git v2.54.0 on Windows

Use a Node.js version compatible with Vite 8.

### Clone the Repository

```bash
git clone https://github.com/Chandrakant1210/yogya.git
cd yogya
```

### Install Dependencies

```bash
npm run setup
```

### Start Development Server

```bash
npm run dev
```

Open the local address displayed in the terminal.

Default development address:

```text
http://localhost:5173
```

### Run Lint Checks

```bash
npm run lint
```

### Generate Production Build

```bash
npm run build
```

### Preview Production Build

```bash
npm run preview
```

Default preview address:

```text
http://localhost:4173
```

### Development Commands

| Command | Description |
|---|---|
| npm run setup | Install prototype dependencies |
| npm run dev | Start development server |
| npm run lint | Run ESLint |
| npm run build | Generate production build |
| npm run preview | Preview production build |

Root commands forward execution to apps/web-prototype.

Future applications will manage their dependencies independently.

---

## 11. AI Capabilities and Boundaries

### AI Is Permitted To

- Transcribe worker speech.
- Extract structured information.
- Recommend relevant qualifications.
- Identify evidence quality issues.
- Detect visible PPE and tools.
- Flag possible duplicate evidence.
- Flag scoring inconsistencies.
- Draft competency profile summaries.

### AI Is Not Permitted To

- Certify workers.
- Make final competency decisions.
- Override human assessors.
- Invent occupational criteria.
- Treat model confidence as proof of competence.
- Make unsupported accuracy claims.

### Proposed Qualification Retrieval Pipeline

```mermaid
flowchart LR
    A[Worker Declaration] --> B[Text and Structured Information]
    B --> C[Embeddings and BM25]
    C --> D[Candidate Retrieval]
    D --> E[Metadata Filtering]
    E --> F[Cross-Encoder Reranking]
    F --> G[Recommendations with Reasons]
    G --> H[Human Confirmation]
```

The system must support abstention when recommendations
are insufficiently supported.

No AI model silently determines an official qualification.

---

## 12. Offline-First Architecture

The proposed worker application is designed to operate
without continuous internet connectivity.

Planned capabilities include:

- Encrypted SQLite database.
- Local assessment session management.
- Offline evidence capture.
- Event-sourced synchronization outbox.
- Idempotency keys.
- Resumable evidence uploads.
- Synchronization retry and recovery.
- Explicit synchronization status.

The current web prototype only simulates offline and
online network conditions.

---

## 13. Blind-First Assessment

The proposed scoring methodology follows these steps:

1. The assessor reviews the captured evidence.
2. The assessor records initial rubric scores.
3. Initial scores are locked.
4. AI evidence hints are revealed.
5. The assessor retains or revises scores.
6. The assessor provides justification.
7. The complete scoring history is recorded.
8. Mandatory safety criteria are evaluated.
9. An authorized human makes the final decision.

The prototype demonstrates selected interactions using
illustrative data and session-only assessment records.

---

## 14. Evidence Integrity

Planned integrity mechanisms include:

- SHA-256 file hashing.
- Perceptual hashing.
- Signed capture manifests.
- Challenge-response capture prompts.
- Device attestation.
- Controlled object storage.
- Hash-chained audit records.
- Daily Merkle roots.

A SHA-256 hash helps establish whether a file has changed
after hashing. It does not prove that the recorded
performance was genuine.

Evidence integrity checks support human assessment.
They do not independently establish worker competence.

---

## 15. Safety and Certification

Mandatory safety requirements must be evaluated
independently of the overall assessment score.

A high total score cannot override a failed mandatory
safety criterion.

### Proposed Assessment Outcomes

- Certify
- Partial - Bridge Training
- Not Yet

Outcome rules and thresholds must be approved by the
relevant assessment authority.

The current prototype does not issue official certification.

---

## 16. Security and Privacy

Proposed security controls include:

- OpenID Connect authentication.
- Role-based access control.
- PostgreSQL row-level security.
- Policy-based authorization.
- Encryption in transit and at rest.
- Secure secret management.
- Restricted evidence access.
- Data minimization.
- Consent and retention policies.
- Audit logging.
- Security testing.

Actual worker evidence, personal information and
credentials must never be committed to the repository.

Production deployment requires privacy and legal review,
including applicable DPDP Act 2023 requirements.

---

## 17. Evaluation Strategy

The proposed evaluation will measure:

| Metric | Purpose |
|---|---|
| Weighted Kappa | Ordinal scoring agreement |
| Krippendorff's Alpha | Inter-assessor reliability |
| Fleiss' Kappa | Multi-assessor categorical agreement |
| Intraclass Correlation | Numerical scoring consistency |
| Bland-Altman Analysis | Score differences and agreement |
| Top-1 and Top-3 Accuracy | Qualification retrieval |
| Scoring Time | Assessment efficiency |
| Evidence Completeness | Evidence collection quality |
| Retake Rate | Capture and workflow effectiveness |
| Adjudication Rate | Assessment disagreement |
| Offline Completion Rate | Offline workflow reliability |
| Synchronization Success | Data transfer reliability |

Evaluation will also consider bootstrap confidence
intervals and fairness across languages and conditions.

The proposed first pilot of 20-30 evidence packs and
3-5 assessors is a feasibility study.

No validated accuracy or performance results are
currently claimed.

---

## 18. Development Roadmap

| Phase | Scope | Status |
|---|---|---|
| 00 | Foundation and repository | In progress |
| Next | Verified trade configuration | Planned |
| Next | Backend and database foundation | Planned |
| Next | Authentication and authorization | Planned |
| Next | Offline-first worker application | Planned |
| Next | Evidence capture and integrity | Planned |
| Next | Production assessor portal | Planned |
| Next | Safety policy engine | Planned |
| Next | Audit trail | Planned |
| Next | Qualification retrieval | Planned |
| Next | Speech recognition | Planned |
| Next | Consistency analysis | Planned |
| Next | Security and reliability testing | Planned |
| Next | Deployment and monitoring | Planned |
| Next | Pilot feasibility evaluation | Planned |

### Proposed Two-Week MVP Sprint

| Days | Proposed Deliverable |
|---|---|
| 1-2 | Repository foundation and documentation |
| 3-4 | Trade configuration and backend foundation |
| 5-6 | Local assessment and offline capture |
| 7-8 | Evidence storage and synchronization |
| 9-10 | Blind-first assessor scoring |
| 11-12 | Illustrative safety gate and audit trail |
| 13 | Integration and regression testing |
| 14 | MVP demonstration and documentation |

This is a proposed engineering target, not a delivery guarantee.
Without expert-approved occupational standards, the MVP
must remain an illustrative demonstration.

### Future Research

- Hardened device attestation.
- RFC 3161 timestamp anchoring.
- RPL camp edge infrastructure.
- Verifiable credentials.
- Federated evaluation.
- Evidence graph.

---

## 19. Git Workflow

### Branching Strategy

| Branch | Purpose |
|---|---|
| main | Reviewed stable changes |
| backup/react-prototype | Preserved original prototype |
| feature/* | Feature development |
| fix/* | Bug fixes |
| docs/* | Documentation updates |
| refactor/* | Architecture improvements |
| test/* | Testing improvements |

### Prototype Reference

```text
v0.1.0-prototype
```

### Development Guidelines

- Keep changes focused and reviewable.
- Run lint and build checks before integration.
- Preserve dependency lockfiles.
- Never commit credentials or actual worker evidence.
- Document implementation status honestly.
- Require human approval for assessment policy changes.
- Review changes before merging into main.

---

## 20. Verification Requirements

Before production deployment or real certification:

- Verify official qualification names and codes.
- Verify official NOS and NSQF levels.
- Obtain expert-approved rubrics.
- Obtain approved mandatory safety criteria.
- Obtain approved assessment outcome policies.
- Review software and model licenses.
- Complete DPDP Act 2023 legal review.
- Implement authentication and authorization.
- Complete security and reliability testing.
- Conduct a documented feasibility pilot.

---

## 21. License

A project license has not yet been selected.

Third-party software and model licenses must be reviewed
before production use or distribution.

---

## 22. Project Maintainer

**Chandrakant Kumar**

Computer Science and Engineering

GitHub: https://github.com/Chandrakant1210

Repository: https://github.com/Chandrakant1210/yogya

---

### Project Vision

Build a transparent, accessible and evidence-centric skill
assessment platform that helps experienced workers demonstrate
their abilities while preserving human accountability.

**Yogya assists human assessors. It does not replace them.**

## Phase 02 - Backend Foundation

The following components are implemented for local demonstration.

| Component | Status |
|---|---|
| FastAPI backend | Implemented |
| PostgreSQL + pgvector | Implemented |
| SQLAlchemy models | Implemented |
| Alembic migrations | Implemented |
| Draft trade package integration | Implemented |
| Demo worker and assessment APIs | Implemented |
| Evidence metadata API | Implemented |
| Evidence request replay handling | Implemented |
| Initial audit event storage | Implemented |
| Health and readiness endpoints | Implemented |
| Backend automated tests | Implemented |
| Authentication and RLS | Pending |
| Flutter offline worker app | Pending |
| Actual evidence upload | Pending |
| Backend blind-first scoring | Pending |
| Backend safety policy enforcement | Pending |
| Hash-chained audit log | Pending |
| Official certification | Disabled |

See backend/README.md and infrastructure/README.md
for local setup instructions.

The React web prototype is not yet connected to these APIs.

This milestone is not a production deployment or an approved
occupational assessment system.

## Phase 03 - Identity and Access Security

The development security foundation includes Keycloak OIDC,
PKCE, JWT authentication, RBAC, PostgreSQL row-level security,
restricted runtime database access and OPA authorization.

Verification: 96 automated tests passed, together with live
assessor authentication and authenticated OPA outage recovery.

See [Phase 03 completion report](docs/phase03-completion.md)
for implementation status and remaining limitations.

Official certification remains disabled.
