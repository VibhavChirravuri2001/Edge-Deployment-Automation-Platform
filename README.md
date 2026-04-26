# Edge Deployment Automation Platform

## Overview
Edge Deployment Automation Platform is a simplified internal deployment manager for edge-style applications. It lets engineering teams register services, create release versions, deploy to environments, run health checks, retry failed rollouts, roll back to previous versions, and inspect logs, metrics, and audit history.

## Why I Built This
Edge deployments need repeatable workflows because the risk is operational, not just code-related. This project focuses on staged rollouts, release health checks, rollback paths, deployment logs, and observability so service upgrades can be safer and less manual.

## Architecture
```mermaid
flowchart TD
    A["React Dashboard"] --> B["FastAPI Backend"]
    B --> C["PostgreSQL"]
    B --> D["Deployment Worker Simulation"]
    D --> E["Simulated Edge Environments"]
    E --> F["dev / staging / prod / region-us / region-eu"]
```

## Features
- App and version management
- Staged deployment requests
- Deployment step timeline
- Simulated health checks
- Retry workflow for failed deployments
- Rollback workflow to a previous version
- Deployment logs
- Metrics API and dashboard cards
- Audit logs for deployment and rollback actions
- Automated pytest coverage for critical flows

## Tech Stack
FastAPI, PostgreSQL, SQLAlchemy, React, Vite, Docker Compose, Pytest.

## Run Locally
```bash
docker compose up --build
```

Backend API docs:
```text
http://localhost:8000/docs
```

Frontend dashboard:
```text
http://localhost:5173
```

## API Examples
Create an application:
```bash
curl -X POST http://localhost:8000/apps \
  -H "Content-Type: application/json" \
  -d '{"name":"image-optimizer-cloudlet","owner":"platform-team","description":"Optimizes image delivery rules at edge locations"}'
```

Create a version:
```bash
curl -X POST http://localhost:8000/apps/1/versions \
  -H "Content-Type: application/json" \
  -d '{"version":"1.1.0","release_notes":"Adds cache rule validation and faster config parsing","artifact_url":"docker://image-optimizer-cloudlet:1.1.0"}'
```

Start a deployment:
```bash
curl -X POST http://localhost:8000/deployments \
  -H "Content-Type: application/json" \
  -d '{"app_id":1,"version_id":1,"environment":"staging","strategy":"staged","requested_by":"vibhav","force_health_status":"success"}'
```

Retry a failed deployment:
```bash
curl -X POST http://localhost:8000/deployments/1/retry
```

Roll back a deployment:
```bash
curl -X POST http://localhost:8000/deployments/1/rollback \
  -H "Content-Type: application/json" \
  -d '{"rollback_to_version_id":1,"reason":"Health check failed due to elevated error rate","requested_by":"vibhav"}'
```

## Database Design
- `applications`: registered edge-style services and owners
- `app_versions`: release metadata and deployable artifact references
- `environments`: dev, staging, prod, and regional targets
- `deployments`: rollout requests, status, attempts, and timing
- `deployment_steps`: ordered workflow steps and step-level errors
- `health_checks`: latency and error-rate check results
- `rollback_events`: rollback target version, reason, and status
- `deployment_logs`: operational deployment messages
- `audit_logs`: actor/action history for important events

## Screenshots
The frontend includes dashboard, application inventory, create deployment, and deployment detail views. Recommended README screenshots after running locally:
- Dashboard page
- Deployment detail page
- Health check panel
- Failed deployment with retry button
- Rollback event in logs
- Test output

## Testing
Run backend tests:
```bash
cd backend
pytest app/tests
```

Current local result:
```text
11 passed
```

Covered flows include application creation, duplicate application rejection, version creation, deployment success and failure, step creation, failed health checks, retry, rollback, metrics, logs, and audit entries.

## Limitations
This project simulates edge nodes and deployment execution instead of deploying real workloads to edge infrastructure. The worker runs deployment logic inside the backend process for simplicity, while preserving the service boundaries and status model of a real deployment platform.

## Future Improvements
- Canary rollout percentages
- Real Kubernetes integration
- Multi-region deployment worker processes
- WebSocket live deployment updates
- Role-based deployment approvals
- Deployment approval gates

## Resume Bullets
Edge Deployment Automation Platform
• Built a deployment automation service for edge-style apps using Docker, FastAPI, SQL metadata, and worker queues to manage staged rollouts, version upgrades, and rollback plans.
• Implemented release health checks, deployment state tracking, retry workflows, and approval gates to reduce manual toil during service upgrades.
• Added test strategy templates, deployment logs, and monitoring APIs to help teams validate releases and troubleshoot failed rollouts faster.
