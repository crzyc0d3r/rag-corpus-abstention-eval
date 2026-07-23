# Chronoflow Overview

Chronoflow is an open-source job scheduler for data teams. It runs recurring jobs, tracks their executions, and records their history in a durable backend.

Chronoflow ships three components. The scheduler daemon is called chronod and evaluates schedules. The command line client is called chronoctl and talks to the daemon. The web dashboard visualizes executions and their history.

Chronoflow is licensed under the Apache-2.0 license. The project accepts contributions under a standard developer certificate of origin.

All daemon settings live in a single file named chronoflow.yaml. The daemon reloads chronoflow.yaml when it receives a SIGHUP signal.
