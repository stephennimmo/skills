---
name: openshift-deploy
description: Deploying applications to Red Hat OpenShift with Kustomize and OpenShift GitOps (Argo CD). Use when adding deployment manifests to a project, writing a Deployment, Service, Route, probes or Kustomize overlays for dev/test/prod, creating Argo CD Applications, handling configuration and secrets on the cluster, building and pushing the image, or promoting a release between environments.
---

Follow the `containers` skill for the image and the `quarkus` skill for health checks and `%prod` configuration. For OpenShift questions beyond this layout (installing the GitOps Operator, cluster setup, other products), use the `openshift` skill. Target OpenShift 5 unless the user names another version.

## Layout

Deployment manifests live in the application repository under `deploy/`:

```
deploy/
├── base/                       # Deployment, Service, Route shared by every environment
├── overlays/
│   ├── dev/                    # namespace, image tag, config for each environment
│   ├── test/
│   └── prod/
└── argocd/                     # one Argo CD Application per environment
```

Copy the templates from this skill's folder, then replace `customerapi` with the project name, `quay.io/example/customerapi` with the image repository, and the `repoURL` and config values with the real ones:

| Template                          | Copy to                 |
| :---                              | :---                    |
| `templates/deploy/base/`          | `deploy/base/`          |
| `templates/deploy/overlays/dev/`  | `deploy/overlays/dev/`  |
| `templates/deploy/overlays/test/` | `deploy/overlays/test/` |
| `templates/deploy/overlays/prod/` | `deploy/overlays/prod/` |
| `templates/deploy/argocd/`        | `deploy/argocd/`        |

- Use Kustomize (built into `oc` as `oc kustomize` and `oc apply -k`). Don't use Helm charts or OpenShift templates for application deployment.
- Write plain Kubernetes resources plus `Route`. Don't use `DeploymentConfig`, which is deprecated.
- Each environment gets its own namespace: `${project}-dev`, `${project}-test`, `${project}-prod`.

## Base

- One `Deployment`, one `Service` and one edge-terminated `Route` that redirects HTTP to HTTPS. A Quinoa project serves the UI and `/api` through the same Route.
- Label everything with `app.kubernetes.io/name` through the Kustomize `labels` field, which also sets the selectors. Don't write selectors by hand.
- Probes use the smallrye-health endpoints on port `8080`: `startupProbe` on `/q/health/started`, `livenessProbe` on `/q/health/live`, `readinessProbe` on `/q/health/ready`. Readiness includes the database check, so a pod with no database stays out of the Service without being restarted.
- Set CPU and memory requests and a memory limit. Don't set a CPU limit. The Containerfile sets `-XX:MaxRAMPercentage=75.0`, so the heap follows the memory limit.
- The container `securityContext` drops all capabilities, disallows privilege escalation, sets `runAsNonRoot` and the `RuntimeDefault` seccomp profile, which the `restricted-v2` SCC admits. Never set `runAsUser`, `fsGroup` or ask for `anyuid`. OpenShift runs the pod as a random UID in group 0, and the hardened image works that way because the app only reads `/deployments`.
- Never use the `latest` image tag. The base names the image `customerapi`; each overlay sets the real repository and tag with `images`.

## Configuration and Secrets

The `%prod` profile reads its connection details from environment variables (see the `quarkus` skill). The Deployment loads them with `envFrom`:

| Variable               | Source                                                        |
| :---                   | :---                                                          |
| `DB_URL`               | `customerapi-config` ConfigMap (overlay `configMapGenerator`) |
| `OIDC_AUTH_SERVER_URL` | `customerapi-config` ConfigMap                                |
| `OIDC_CLIENT_ID`       | `customerapi-config` ConfigMap                                |
| `DB_USERNAME`          | `customerapi-db` Secret, created on the cluster               |
| `DB_PASSWORD`          | `customerapi-db` Secret, created on the cluster               |

- Non-secret config goes in the overlay's `configMapGenerator`. The generated name has a content hash, so changing a value rolls the pods.
- Never commit a `Secret` manifest, even base64-encoded (see the `git` skill). Create it once per namespace with `oc` (see Setting Up an Environment). If the cluster runs the External Secrets Operator or Sealed Secrets, use that instead and commit only the `ExternalSecret` or `SealedSecret`.
- Argo CD leaves the hand-made Secret alone because it is not in Git, so `prune` doesn't delete it.

## Overlays

- Each overlay sets `namespace`, `images` and the `configMapGenerator` values for its environment.
- Put environment differences in the overlay as patches (the prod template raises `replicas` to 2). Keep the base identical for every environment.
- Check every overlay renders before committing:

```shell
for env in dev test prod; do oc kustomize deploy/overlays/$env > /dev/null && echo "$env ok"; done
```

## Argo CD Applications

Deploy with Red Hat OpenShift GitOps. Each environment has an `Application` in the `openshift-gitops` namespace that points at its overlay on `main`:

- dev and test sync automatically with `prune` and `selfHeal`.
- prod has no `syncPolicy`. Someone reviews the diff and syncs it by hand in the Argo CD UI (or with `argocd app sync customerapi-prod`).
- Don't set `CreateNamespace=true`. Create and label the namespace yourself, as the GitOps docs require.

## Setting Up an Environment

Once per environment, as a user who can create namespaces (shown for dev):

```shell
APP=customerapi
ENV=dev
oc create namespace ${APP}-${ENV}
oc label namespace ${APP}-${ENV} argocd.argoproj.io/managed-by=openshift-gitops

read -rp "DB username: " DB_USERNAME
read -rsp "DB password: " DB_PASSWORD; echo
oc create secret generic ${APP}-db -n ${APP}-${ENV} \
  --from-literal=DB_USERNAME="${DB_USERNAME}" \
  --from-literal=DB_PASSWORD="${DB_PASSWORD}"

oc apply -f deploy/argocd/${APP}-${ENV}.yaml
oc get application ${APP}-${ENV} -n openshift-gitops
```

- The label lets the Argo CD instance in `openshift-gitops` manage the namespace. Without it, syncs fail with permission errors.
- `read -s` keeps the password out of shell history.
- Without Argo CD (a personal sandbox, for example), apply the overlay directly: `oc apply -k deploy/overlays/dev`.

## Releasing and Promoting

Build and push a versioned image, then change the tag in Git. Never `oc set image` or edit resources on the cluster, because `selfHeal` reverts it.

```shell
VERSION=1.0.1
./mvnw package
podman build -t quay.io/example/customerapi:${VERSION} .
podman push quay.io/example/customerapi:${VERSION}

cd deploy/overlays/dev
kustomize edit set image customerapi=quay.io/example/customerapi:${VERSION}
```

- Commit and push the overlay change. Argo CD rolls out dev.
- Promote by setting the same tag in `overlays/test`, then `overlays/prod`, each in its own commit. Sync prod by hand after reviewing the diff.
- Without the `kustomize` CLI, edit `newTag` in the overlay's `kustomization.yaml`.
