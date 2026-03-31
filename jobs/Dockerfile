FROM python:3.12-slim

WORKDIR /app

COPY jobs/requirements.txt /app/jobs/requirements.txt
RUN pip install --no-cache-dir -r /app/jobs/requirements.txt

COPY . /app

CMD ["python", "-m", "jobs.planton_jobs.run_daily_refresh", "--dry-run"]
