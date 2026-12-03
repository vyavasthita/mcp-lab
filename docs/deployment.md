# Deployment direction

The repository's Compose configuration is for local learning and integration testing. It is provider-neutral and is not a production deployment template.

When choosing a hosting platform:

1. Build and publish each server image independently from its own directory.
2. Configure the platform to run the server with Streamable HTTP and the platform's required port binding.
3. Add platform-specific health checks, secrets management, authentication, and ingress/network rules.
4. Keep local Compose and host `uv` workflows usable without provider credentials.

Do not deploy the Inspector as a public service. It is a development interface intended to inspect servers locally.
