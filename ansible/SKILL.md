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
ORG=exarep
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
  echo '---' > inventories/${env}/hosts.yaml
  echo '---' > inventories/${env}/group_vars/all/vars.yaml
done
echo '---' > playbooks/pb-site.yaml
printf -- '---\ncollections: []\n' > collections/requirements.yaml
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

## Playbook Conventions

- Every playbook starts with a `name` and clearly declares `hosts`, `become`, and any `vars_files` or `roles`.
- Use descriptive `name` fields on every play and every task. Never leave a task unnamed.
- Prefer roles and `ansible.builtin.include_role` / `ansible.builtin.import_role` for reusable logic. Keep playbooks thin orchestrators.
- Use tags for selective execution. Apply tags to roles and task includes, not to individual tasks inside a role.
- Group related tasks with `block` / `rescue` / `always` for error handling.

```yaml
---
- name: Configure web servers
  hosts: webservers
  become: true

  roles:
    - role: base
      tags: [base]
    - role: webserver
      tags: [webserver]

  tasks:
    - name: Verify service is running
      ansible.builtin.systemd:
        name: httpd
        state: started
        enabled: true
      tags: [verify]
```

## Role Conventions

- Role names use snake_case: `install_packages`, `configure_firewall`.
- Put default variable values in `defaults/main.yaml`. Put internal constants in `vars/main.yaml`.
- Prefix all role variables with the role name to avoid collisions: `webserver_port`, `webserver_document_root`.
- Handlers restart or reload services. Always use `ansible.builtin.service` or `ansible.builtin.systemd` in handlers. Use `notify` on the tasks that change configuration.
- Templates use the `.j2` extension and live in the role's `templates/` folder.

```yaml
# roles/webserver/defaults/main.yaml
---
webserver_port: 8080
webserver_document_root: /var/www/html
```

```yaml
# roles/webserver/handlers/main.yaml
---
- name: Restart httpd
  ansible.builtin.systemd:
    name: httpd
    state: restarted
    enabled: true
```

## Task Conventions

- Always use FQCN: `ansible.builtin.copy`, `ansible.builtin.template`, `ansible.builtin.dnf`, `ansible.posix.firewalld`.
- Prefer `ansible.builtin.dnf` over `ansible.builtin.yum` (RHEL 8+ and Fedora).
- Tasks must be idempotent. Avoid `ansible.builtin.command` and `ansible.builtin.shell` when a purpose-built module exists. When shell is unavoidable, add `creates`, `removes`, or `changed_when` / `failed_when` to maintain idempotency.
- Use `ansible.builtin.template` over `ansible.builtin.copy` when the file needs variable substitution.
- Use `ansible.builtin.assert` for pre-flight validation of required variables.
- Use `loop` (not `with_items`) for iteration.

```yaml
- name: Install required packages
  ansible.builtin.dnf:
    name: "{{ item }}"
    state: present
  loop:
    - httpd
    - firewalld
    - mod_ssl

- name: Deploy configuration
  ansible.builtin.template:
    src: httpd.conf.j2
    dest: /etc/httpd/conf/httpd.conf
    owner: root
    group: root
    mode: "0644"
  notify: Restart httpd
```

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

- Never commit unencrypted secrets. Add vault password files to `.gitignore`.

## Inventory

Use YAML format for inventory files. Group hosts by role and environment.

```yaml
# inventories/dev/hosts.yaml
---
all:
  children:
    webservers:
      hosts:
        web01.dev.example.com:
        web02.dev.example.com:
    databases:
      hosts:
        db01.dev.example.com:
```

## Containers

Follow the `containers` skill for Podman, file naming and image sources.

- Use `containers.podman.podman_container` and `containers.podman.podman_image`, not Docker modules.
- Add `containers.podman` to `collections/requirements.yaml`.

## Linting

Run `ansible-lint` before committing. The project `requirements.txt` should include `ansible-lint`.

```shell
source .venv/bin/activate
ansible-lint playbooks/
```

Address all warnings. In particular: every task must have a `name`, FQCN must be used, and `command`/`shell` tasks must have `changed_when` defined.

## `.gitignore`

The project-creation script writes `.gitignore`. Keep `.venv/`, `*.retry`, `collections/ansible_collections/`, `.vault_password`, `__pycache__/` and `*.pyc` in it.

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
