# Deployment and infrastructure

## Core

- Before infrastructure/deployment changes, inspect setup and current settings;
  for existing deployments, read applicable operational guidance. If required
  guidance or settings are unavailable, stop the affected change and report gaps.
- Reuse resources and choose the smallest safe change. Preserve hosting, domains,
  and deployment configuration unless the task requires otherwise. Assess security,
  availability, compatibility, data preservation, and financial impact.
  Before high-impact rollouts, identify the checked artifact or configuration,
  exposure plan, health signals, stop criteria, and verified recovery or roll-forward
  steps. Account for changed data and configuration. Use protected environments
  and staged exposure where supported and appropriate.
- Deploy validated revisions/artifacts. Deployment (including production), website
  publication, and infrastructure provisioning require existing authorization or
  explicit approval. Explain material cost and operational consequences first.
- Get explicit approval for new paid services or material spend beyond the agreed
  budget. Resolve uncertain billing impact before the action that could incur it.
