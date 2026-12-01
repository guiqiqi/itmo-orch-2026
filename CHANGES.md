# ITMO 2026 Containers & Orch

## Lab 1 - Good and bad Dockerfiles

This lab explores Dockerfile best practices by comparing two Docker images for the same Flask application. It demonstrates common mistakes in container image construction and shows how to improve security, reproducibility, and efficiency through proper base image selection, dependency management, file handling, and non-root execution. It also covers persistent volume storage, secure container runtime configurations, and scenarios where containers may not be the best choice.

Changes made: 2026.11.07


## Lab2 - Docker Compose

Lab 2 adds a Docker Compose project containing a one-time database initialization service, a PostgreSQL service, and a Flask notes application. The services use a shared named network, fixed container names, health checks, a persistent database volume, and environment variables from .env.

Changes made: 2026.11.17


## Lab 3 - Kubernetes

Lab 3 deploys Nextcloud and PostgreSQL to a local Kubernetes cluster. The project separates non-sensitive configuration from secrets, adds persistent storage and startup/readiness/liveness probes, restricts the PostgreSQL application role, and documents the manifest deployment order and scaling behavior.

Changes made: 2026.11.30


## Lab 4 - More Kubernetes

Lab 4 在 Kubernetes 中部署了一个由 Flask Notes API 和 PostgreSQL 组成的双服务系统。API 使用自定义 Docker 镜像和数据库初始化 Init Container；PostgreSQL 使用 PVC 保存数据；配置与凭据分别存放在 ConfigMap 和 Secret 中；API 与数据库通过 Service 通信。两个 Deployment 均配置资源限制和健康探针，并使用标准应用标签进行选择与管理。README 记录了部署步骤、API 测试、PVC 持久化实验以及实际运行截图。

Changes made: 2026.12.01
