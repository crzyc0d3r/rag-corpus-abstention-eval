# Security

API access is authenticated with tokens. Create a token with the chronoctl token create command.

Tokens expire after 90 days by default. Expired tokens are rejected by the daemon and must be rotated.

Chronoflow ships three RBAC roles: admin, operator, and viewer. The admin role manages tokens, the operator role manages jobs, and the viewer role has read access to the dashboard.
