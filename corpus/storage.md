# Storage Backends

Chronoflow supports multiple storage backends for execution history. SQLite is the default backend and requires no extra services, which suits single-node installs.

PostgreSQL is the supported backend for high availability installs. Point the storage.dsn key in chronoflow.yaml at the PostgreSQL connection string.

Execution history is pruned automatically. The retention_days setting defaults to 14 and controls how many days of history are kept.
