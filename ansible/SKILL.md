---
name: ansible
description: Ansible conventions. Use when creating an Ansible project or iac- repository, or when writing, generating or reviewing any Ansible code, including playbooks, roles, inventories and group_vars, collections, Ansible Vault secrets, ansible-lint, ansible.cfg, and managing Podman containers with Ansible.
---

Follow the `markdown` skill for README and documentation conventions.
Follow the `git` skill for secrets, `.yaml` naming and commits.

## Stack

- Target platforms: RHEL and Fedora (use `dnf`, not `apt`).
- Preferred cloud: AWS, `us-east-2` region.
- Python environment: `.venv` at the project root. Install with `pip install -r requirements.txt`.
- Always use **FQCN** (Fully Qualified Collection Names) for all module actions, including builtins: `ansible.builtin.copy`, not `copy`.
- Use Ansible Vault for any secrets that must live alongside the code, and prefer external secret stores (e.g., AWS Secrets Manager with ExternalSecretsOperator) in production.

## Creating a New Ansible Project

Ansible projects live in repositories prefixed with `iac-` under the organization folder `~/projects/github/${organization_name}/iac-${project_name}`.

```shell
ORG=example
PROJECT=platform
REPO_DIR=~/projects/github/${ORG}/iac-${PROJECT}
mkdir -p ${REPO_DIR} && cd ${REPO_DIR}
git init

cat > .gitignore <<'EOF'
.venv/
*.retry
collections/ansible_collections/
.vault_password
__pycache__/
*.pyc
EOF

python3 -m venv .venv
source .venv/bin/activate
echo "ansible" > requirements.txt
echo "ansible-lint" >> requirements.txt
pip install -r requirements.txt

mkdir -p playbooks roles collections
for env in dev test prod; do
  mkdir -p inventories/${env}/{group_vars/all,host_vars}
  printf -- '---\nall:\n  children: {}\n' > inventories/${env}/hosts.yaml
  echo '---' > inventories/${env}/group_vars/all/vars.yaml
done
printf -- '---\n- name: Configure all hosts\n  hosts: all\n  roles: []\n' > playbooks/pb-site.yaml
printf -- '---\ncollections: []\n' > collections/requirements.yaml
printf -- '---\nprofile: production\n' > .ansible-lint
touch README.md
# Copy templates/ansible.cfg from this skill's folder to the project root here.

git add . && git commit -m 'chore: initialize ansible project'
```

- Write `.gitignore` before the first `git add` so `.venv/` is never committed.
- Git does not track empty folders, so seed each folder with the starter file it needs.

Always add a `README.md` covering clone, create the venv, install deps, and how to run the playbooks.

## Project Structure

```
iac-${project_name}/
├── ansible.cfg
├── inventories/
│   ├── dev/
│   │   ├── hosts.yaml
│   │   ├── group_vars/
│   │   │   └── all/
│   │   │       ├── vars.yaml
│   │   │       └── vault.yaml
│   │   └── host_vars/
│   ├── test/
│   │   └── ...                 # same layout as dev
│   └── prod/
│       └── ...                 # same layout as dev
├── playbooks/
│   ├── pb-site.yaml
│   ├── pb-provision.yaml
│   └── pb-configure.yaml
├── roles/
│   └── example_role/
│       ├── defaults/
│       │   └── main.yaml       # cross-environment defaults
│       ├── files/
│       ├── handlers/
│       │   └── main.yaml
│       ├── meta/
│       │   └── main.yaml
│       ├── tasks/
│       │   └── main.yaml
│       ├── templates/
│       └── vars/
│           └── main.yaml
├── collections/
│   └── requirements.yaml
├── requirements.txt
├── .gitignore
└── README.md
```

- **Playbooks** go in the `playbooks/` folder and are prefixed with `pb-`: `pb-site.yaml`, `pb-provision.yaml`, `pb-deploy.yaml`.
- **Roles** go in the `roles/` folder. Use `ansible-galaxy role init` to scaffold new roles, then rename any `.yml` files to `.yaml`.
- **Inventories** are organized by environment: `inventories/dev/`, `inventories/test/`, `inventories/prod/`.
- Do not create `group_vars/`, `host_vars/`, `files/` or `templates/` at the project root. Ansible only loads `group_vars`/`host_vars` next to the inventory or the playbook, and resolves `files`/`templates` relative to the playbook or role, so root-level folders are silently ignored.
- Cross-environment defaults go in each role's `defaults/main.yaml`. Role defaults have the lowest precedence, so environment values always win.
- Environment-specific values go in `inventories/${env}/group_vars/` and `inventories/${env}/host_vars/`.
- Static files and Jinja2 templates live in the role that uses them (`roles/${role}/files/`, `roles/${role}/templates/`).

## `ansible.cfg`

Copy `templates/ansible.cfg` from this skill's folder to the project root. It points at the `dev` inventory, the project's `roles/` and `collections/`, uses YAML output, and becomes root with sudo.

- Keep SSH host key checking on. Never set `host_key_checking = False` in `ansible.cfg`. For throwaway dev hosts only, disable it for a single run with `ANSIBLE_HOST_KEY_CHECKING=False ansible-playbook ...`.

## Collections

Declare collection dependencies in `collections/requirements.yaml` and install them before running playbooks. Install everything from Ansible Galaxy.

```yaml
collections:
  - name: ansible.posix
  - name: amazon.aws
  - name: community.general
  - name: fedora.linux_system_roles
```

- Never list `ansible.builtin`. It ships with ansible-core and is not installable from Galaxy.
- For RHEL system roles, use `fedora.linux_system_roles` (Galaxy), not `redhat.rhel_system_roles` (Automation Hub only).

```shell
ansible-galaxy collection install -r collections/requirements.yaml
```

## Playbooks and Roles

`ansible-lint` with the `production` profile enforces general good practice (named tasks, FQCN, `changed_when` on `command`/`shell`, role variable prefixes). These are the project's own rules on top of that:

- Keep playbooks thin. A playbook maps host groups to roles; task logic lives in roles.
- Put tags on the roles in the playbook (`- role: webserver` with `tags: [webserver]`), not on individual tasks inside a role.
- Role names use snake_case (`configure_firewall`), and every role variable is prefixed with the role name (`webserver_port`).
- Put overridable values in `defaults/main.yaml` and internal constants in `vars/main.yaml`.
- Start each role's `tasks/main.yaml` with `ansible.builtin.assert` checks for the variables it requires.
- Use `ansible.builtin.dnf`, never `yum` or `apt`.

## Variables and Secrets

- Use `inventories/${env}/group_vars/` and `inventories/${env}/host_vars/` for inventory-scoped variables. Make each group a folder (`group_vars/all/`) so clear-text and encrypted files sit side by side.
- Encrypt sensitive values with Ansible Vault in a file named `vault.yaml` next to the `vars.yaml` it belongs to: `inventories/${env}/group_vars/all/vault.yaml`.
- Reference vault variables with a `vault_` prefix and assign them to normal variable names in the clear-text file so the mapping is obvious:

```yaml
# inventories/dev/group_vars/all/vars.yaml
db_password: "{{ vault_db_password }}"

# inventories/dev/group_vars/all/vault.yaml (vault-encrypted)
vault_db_password: supersecret
```

- Keep the vault password file out of git (`.vault_password` is in `.gitignore`).

## Inventory

- One YAML inventory per environment (`inventories/${env}/hosts.yaml`), with hosts grouped by role (`webservers`, `databases`) under `all.children`.

## Containers

Follow the `containers` skill for Podman, file naming and image sources.

- Use `containers.podman.podman_container` and `containers.podman.podman_image`, not Docker modules.
- Add `containers.podman` to `collections/requirements.yaml`.

## Linting

The init script writes `.ansible-lint` with `profile: production`. Run `ansible-lint` from the project root (no path argument, so it lints everything) and fix every finding before committing. Don't add `skip_list` entries or `# noqa` comments without telling the user why.

## Running Playbooks

```shell
source .venv/bin/activate
ansible-galaxy collection install -r collections/requirements.yaml

# Run against a specific environment
ansible-playbook -i inventories/dev/hosts.yaml playbooks/pb-site.yaml

# Run with tags
ansible-playbook -i inventories/dev/hosts.yaml playbooks/pb-site.yaml --tags "base,webserver"

# Run with vault
ansible-playbook -i inventories/prod/hosts.yaml playbooks/pb-site.yaml --ask-vault-pass
```
