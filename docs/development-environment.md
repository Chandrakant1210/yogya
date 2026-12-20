# Yogya - Development Environment

Verification date: 20 December 2026

## 1. Development Hardware

| Component | Configuration |
|---|---|
| Laptop | HP Victus |
| Processor | AMD Ryzen 7 260 |
| CPU cores | 8 cores / 16 threads |
| Usable RAM | 23.14 GB |
| GPU | NVIDIA GeForce RTX 5050 Laptop |
| GPU architecture | Blackwell |
| GPU VRAM | Approximately 8 GB |
| Operating system | Windows 11 Home |
| Virtualization | WSL2 verified |

## 2. Development Tools

| Tool | Verified version |
|---|---|
| Git | 2.54.0 |
| Node.js | 24.15.0 |
| npm | 12.0.2 |
| Python | 3.11.9 |
| Docker | 29.8.0 |
| Docker Compose | 5.5.1 |
| Flutter | 3.50.3 |
| Dart | 3.14.3 |
| Java | OpenJDK 25.0.4.1 |
| Gradle | 9.5.0 |
| Kotlin | 2.3.20 |

## 3. Android Development

- Android SDK platforms: API 36 and API 37.
- Android build tools: 36.0.0.
- Required NDK: 28.2.13676358.
- Android emulator: API 37, x86_64.
- Android SDK licenses accepted.
- Flutter analysis passed.
- Flutter unit test passed.
- Debug APK compilation passed.
- APK installation and emulator launch passed.

These tests used a temporary Flutter application outside the
Yogya repository. The actual worker application is not yet implemented.

## 4. Python Environment Isolation

Backend environment:

    backend/.venv/

AI environment:

    ai/.venv/

Both environments are excluded from Git.

Backend and AI dependencies must remain independently managed.

## 5. AI Development Environment

| Component | Verified version |
|---|---|
| Python | 3.11.9 |
| pip | 26.3.1 |
| PyTorch | 2.11.0+cu128 |
| TorchVision | 0.26.0+cu128 |
| TorchAudio | 2.11.0+cu128 |
| NumPy | 2.4.6 |
| Pillow | 13.0.0 |
| CUDA runtime | 12.8 |
| NVIDIA driver | 610.91 |
| Compute capability | 12.0 |
| cuDNN | 9.19.0 |

CUDA availability: True

Native GPU architecture support: sm_120

Standalone CUDA Toolkit is not required for the verified
PyTorch wheel-based computation.

## 6. GPU Smoke Test

- Operation: FP32 matrix multiplication.
- Matrix dimensions: 2048 x 2048.
- Execution device: cuda:0.
- Observed GPU computation time: 3.233 ms.
- Allocated GPU memory: 72.12 MiB.
- CPU/GPU numerical consistency: Passed.

This is a synthetic environment smoke test, not an AI model
accuracy evaluation or production performance benchmark.

## 7. Proposed Development Ports

| Service | Proposed host port |
|---|---|
| Web prototype | 5173 |
| Assessor portal | 3001 |
| FastAPI backend | 8001 |
| PostgreSQL | 5433 |
| Redis, if required | 6381 |
| Keycloak | 8081 |
| S3-compatible storage API | 9002 |
| Storage console | 9003 |
| Temporal | 7234 |
| Grafana | 3002 |
| Prometheus | 9091 |

Ports are proposed to reduce conflicts with existing local
projects. Availability must be checked before deployment.

## 8. Resource Management

- Keep backend and AI Python environments separate.
- Avoid committing virtual environments or model weights.
- Use dedicated Docker networks and volumes for Yogya.
- Close unused emulators during GPU-intensive development.
- Store large models and datasets outside the repository.
- Do not delete existing Docker containers or volumes
  belonging to other projects.

## 9. Known Issues and Limitations

- Initial Gradle TLS download failures were observed.
  Subsequent builds succeeded, but the root cause is unconfirmed.
- An incomplete Android NDK installation was repaired.
- Android build deprecation warnings remain non-blocking.
- Windows desktop Flutter development is outside the current scope.
- AI model inference and accuracy have not been evaluated.
- Production infrastructure has not been deployed.
- Official occupational standards and safety criteria require verification.

## 10. AI Assessment Boundaries

AI may assist with transcription, retrieval, evidence quality
checks and evidence hints.

AI must not independently score, certify or override an assessor.

Final certification remains human-controlled and subject to
approved assessment policies and mandatory safety gates.
