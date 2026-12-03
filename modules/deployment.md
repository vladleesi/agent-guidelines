# Deployment and infrastructure

## Core

- Before changes that affect a shared or production environment, inspect the
  setup, current settings, and operational guidance; if required information is
  unavailable, stop that change and report the gap.
- Reuse resources and choose the smallest safe change; preserve hosting, domains,
  and deployment configuration unless the task requires otherwise. Assess security,
  availability, compatibility, data preservation, and cost.
- Before high-impact rollouts, identify the checked artifact or configuration,
  exposure plan, health signals, stop criteria, and verified recovery or
  roll-forward steps, including for changed data and configuration. Use protected
  environments and staged exposure where supported.
- For declarative infrastructure (for example Terraform, Pulumi, or Kubernetes
  manifests), show the plan or diff and get approval before applying it to a
  shared environment.
- Deploy validated revisions or artifacts. When seeking approval, explain material
  cost and operational consequences, including recurring spend.
