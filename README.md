# Fullstack for DevOps

A demo microservices project for people learning DevOps: many web
applications running as independent services that talk to each other,
built the way a full-stack developer builds real systems — and shipped
the way a DevOps engineer ships them.

**Start here:** [GOAL.md](GOAL.md) explains what this repository is going
to become, why it exists, and the order it will be built in.

## Where things stand

| Phase | What | Status |
|---|---|---|
| 0 | Goal defined (this README + GOAL.md) | ✅ Done |
| 1 | Flask server with a full feature set | 🔜 Next — feature list being defined |
| 2 | Frontend web app talking to the Flask server | Planned |
| 3 | More services + service-to-service communication (REST, events, more) | Planned |
| 4 | API gateway | Planned |
| 5 | DevOps layers: Docker, Compose, CI/CD, Kubernetes, Terraform, observability | Planned, layered in as services land |

## The idea in one paragraph

Most DevOps tutorials deploy a toy "hello world" app. This repository
builds the kind of system DevOps actually runs in production — multiple
services, each with its own API, data, tests, and container — and then
layers real DevOps practice on top of it. Learners can clone it, run the
cluster locally, and follow each commit to see how a full-stack system
and its delivery pipeline grow together.

## First build: the Flask server

Phase 1 is a Python **Flask** server implementing the feature list that
will be recorded in [GOAL.md](GOAL.md). It will be built feature by
feature, with tests, environment-based configuration, and a Dockerfile
from the start.

## License

Demo/learning project. Code will be published here as each phase lands.
