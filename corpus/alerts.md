# Alerting

Chronoflow can notify on failed executions through two channels: a webhook channel and an email channel.

The webhook channel posts a JSON payload to the URL configured under alerts.webhook_url in chronoflow.yaml.

Alert delivery is rate limited to 1 alert per minute for each job. This protects downstream systems from alert storms.
