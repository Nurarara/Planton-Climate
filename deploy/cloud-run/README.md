# Cloud Run Deployment

This repo is structured for three deployable units:

- `apps/web`: public Next.js frontend
- `apps/api`: FastAPI backend
- `jobs`: scheduled refresh job

## Recommended Services

- `planton-climate-web`
- `planton-climate-api`
- `planton-climate-refresh`

## Example Build Steps

### API

```bash
gcloud run deploy planton-climate-api \
  --source . \
  --region europe-west2 \
  --dockerfile apps/api/Dockerfile \
  --allow-unauthenticated
```

### Web

```bash
gcloud run deploy planton-climate-web \
  --source . \
  --region europe-west2 \
  --dockerfile apps/web/Dockerfile \
  --allow-unauthenticated \
  --set-env-vars NEXT_PUBLIC_API_BASE_URL=https://planton-climate-api-xxxx.run.app
```

### Daily Refresh Job

```bash
gcloud run jobs deploy planton-climate-refresh \
  --source . \
  --region europe-west2 \
  --dockerfile jobs/Dockerfile
```

## Scheduler

Trigger the job daily:

```bash
gcloud scheduler jobs create http planton-climate-refresh-daily \
  --schedule="0 6 * * *" \
  --uri="https://run.googleapis.com/apis/run.googleapis.com/v1/namespaces/PROJECT_ID/jobs/planton-climate-refresh:run" \
  --http-method=POST \
  --oauth-service-account-email=SCHEDULER_SERVICE_ACCOUNT
```

## Environment

Use `deploy/cloud-run/env.example` as the base for runtime configuration.
