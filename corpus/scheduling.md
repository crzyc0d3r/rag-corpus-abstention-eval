# Scheduling Jobs

Schedules use standard five-field cron syntax. The aliases @hourly, @daily, and @weekly are also accepted.

Failed executions are retried with an exponential backoff policy. The default max_retries value is 3. The backoff base is 30 seconds and doubles after every failed retry.

Schedule evaluation uses the UTC timezone by default. A different timezone can be set for the whole daemon with the timezone key in chronoflow.yaml.
