---
name: quarkus
description: Quarkus project conventions. Use when creating or changing any Quarkus project, including project creation, extensions, health checks, application.yaml configuration and profiles, dev services, Panache entities, Flyway migrations and PostgreSQL schema, test data, tests, Protobuf/gRPC definitions, and Containerfiles.
---

Follow the `java` skill for general Java conventions (records, Optional, constructor injection, validation).
For REST endpoints and the Resource → Service → Repository layering, also follow the `quarkus-rest` skill.
Follow the `git` skill for secrets, README upkeep, `.yaml` naming and commits.

## Creating a Project

Use the latest Quarkus platform stream and the Java LTS from the `java` skill:

```shell
PROJECT=customerapi
quarkus create app com.example:$PROJECT --no-code --java=25 \
  --extensions=rest-jackson,smallrye-openapi,smallrye-health,hibernate-orm-panache,jdbc-postgresql,flyway,hibernate-validator,oidc,config-yaml
cd $PROJECT
mv src/main/resources/application.yml src/main/resources/application.yaml
rm -r src/main/docker
```

- `quarkus create` generates `application.yml`; rename it (see the `git` skill's `.yaml` rule).
- Delete `src/main/docker/`. Containerfiles come from this skill's templates (see Containerfiles).
- Add the test-only dependencies from the `quarkus-rest` skill's Testing section; they are not extensions.

## Project Basics

- API projects listen on port 8080.
- Use dev services whenever running locally. Don't hand-configure a local database or OIDC server.
- Read secrets (passwords, client secrets, tokens) from environment variables in `%prod`.

## Extensions

Add extensions with Maven: `./mvnw quarkus:add-extension -Dextensions="<extension>"`.

| Extension                       | Purpose                                                                |
| :---                            | :---                                                                   |
| `quarkus-config-yaml`           | `application.yaml` configuration                                       |
| `quarkus-rest-jackson`          | REST endpoints with JSON (pulls in `quarkus-rest`)                     |
| `quarkus-smallrye-openapi`      | OpenAPI document and Swagger UI                                        |
| `quarkus-smallrye-health`       | `/q/health/live` and `/q/health/ready` (readiness checks the database) |
| `quarkus-hibernate-orm-panache` | Panache entities and repositories                                      |
| `quarkus-jdbc-postgresql`       | PostgreSQL driver and dev service                                      |
| `quarkus-flyway`                | Schema migrations                                                      |
| `quarkus-hibernate-validator`   | Bean Validation                                                        |
| `quarkus-oidc`                  | OIDC authentication and Keycloak dev service                           |

## Configuration

Configuration lives in `src/main/resources/application.yaml` and uses the `%dev`, `%test`, `%prod` profile structure.

- Turn off the banner.
- Serve REST endpoints under `/api` with `quarkus.rest.path`. Resources then use `@Path("/v1/...")` (see the `quarkus-rest` skill), and paths outside `/api` stay free for a UI.
- Leave datasource and OIDC server settings unset in `%dev` and `%test` so dev services start PostgreSQL and Keycloak automatically.
- Set real connection details only in `%prod`, read from environment variables.

```yaml
quarkus:
  banner:
    enabled: false
  rest:
    path: /api
  flyway:
    migrate-at-start: true
    locations: db/migration

"%dev":
  quarkus:
    flyway:
      locations: db/migration,db/testdata

"%test":
  quarkus:
    flyway:
      locations: db/migration,db/testdata

"%prod":
  quarkus:
    datasource:
      jdbc:
        url: ${DB_URL}
      username: ${DB_USERNAME}
      password: ${DB_PASSWORD}
    oidc:
      auth-server-url: ${OIDC_AUTH_SERVER_URL}
      client-id: ${OIDC_CLIENT_ID}
```

## Panache Entities

Entities are accessed only through repositories (see Repository in the `quarkus-rest` skill).

- Suffix is `Entity`: `PersonEntity`, `CarEntity`.
- Always annotate the class with both `@Entity(name = "...")` and `@Table(name = "...")`. The entity name is the plain noun without the `Entity` suffix, and the table name is the exact table: `CustomerEntity` has `@Entity(name = "Customer")` and `@Table(name = "customer")`.
- The ID follows the entity name, never just `id`: `PersonEntity` has `personId`, mapped to the column `person_id`.
- Every field has `@Column` with `name` set, plus `nullable` matching the schema.
- Validate fields with Jakarta Validation annotations that reference messages in `ValidationMessages.properties`.
- Fields are public.
- Map `created_at`/`updated_at` to `Instant` fields with `@CreationTimestamp` and `@UpdateTimestamp` so Hibernate maintains them. Mark `createdAt` `updatable = false`.
- `equals` compares the ID only, and only when it is not null; `hashCode` returns `getClass().hashCode()`. Comparing every field, or hashing the ID, breaks `Set`s and Hibernate's persistence context once a new entity is saved and gets its generated ID.
- `toString` lists the columns. Never include lazy associations.

```java
@Entity(name = "Customer")
@Table(name = "customer")
public class CustomerEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Column(name = "customer_id", nullable = false)
    public Integer customerId;

    @NotBlank(message = "{customer.name.required}")
    @Column(name = "name", nullable = false)
    public String name;

    @CreationTimestamp
    @Column(name = "created_at", nullable = false, updatable = false)
    public Instant createdAt;

    @UpdateTimestamp
    @Column(name = "updated_at", nullable = false)
    public Instant updatedAt;

    @Override
    public boolean equals(Object o) {
        return o instanceof CustomerEntity other && customerId != null && customerId.equals(other.customerId);
    }

    @Override
    public int hashCode() {
        return getClass().hashCode();
    }

    @Override
    public String toString() {
        return "CustomerEntity{customerId=" + customerId + ", name='" + name + "'}";
    }
}
```

## Database Schema (Flyway + PostgreSQL)

Use Flyway for all schema management. Migrations go in `src/main/resources/db/migration`.

- Table names are singular: `customer`, not `customers`. Exception: use `users` for a user table because `user` is a reserved word.
- The primary key is the entity root table name plus `_id`: `customer` has `customer_id`.
- Use `SERIAL` for primary keys and `INT` for foreign keys. Do not use UUID. Map these IDs to `Integer` in Java.
- Always restart the primary key sequence at `10000000` (8 digits).
- Use `TEXT` for alphanumeric data, not `VARCHAR`.
- Add `created_at` and `updated_at` as `TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP` where it makes sense, never `TIMESTAMP`. The entity keeps them current (see Panache Entities).

```sql
CREATE TABLE customer (
    customer_id SERIAL PRIMARY KEY,
    name        TEXT        NOT NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

ALTER SEQUENCE customer_customer_id_seq RESTART 10000000;
```

- After renaming or deleting a migration, run `./mvnw clean`. Stale copies in `target/classes` still run.

### Test data
- Put test data in the repeatable migration `src/main/resources/db/testdata/R__testdata.sql`. Flyway runs repeatable migrations after every versioned one, whatever the version scheme.
- Flyway re-runs it whenever its content changes, so make every insert idempotent with `ON CONFLICT (...) DO NOTHING`:
```sql
INSERT INTO customer (customer_id, name) VALUES
    (1, 'Acme Corp'),
    (2, 'Globex')
ON CONFLICT (customer_id) DO NOTHING;
```
- Use primary key values below the sequence start (for example `1`, `2`, `3`) so test rows are easy to find and delete.
- Only `%dev` and `%test` load `db/testdata`. `%prod` never does (see Configuration).

## Testing

Extensive tests are required, not optional.
- Use `@QuarkusTest`, backed by dev services and the `db/testdata` rows. Don't mock the database.
- Copy `templates/HealthTest.java` from this skill's folder. It checks liveness and that readiness includes the database check, which OpenShift probes rely on.
- For REST endpoint coverage, see Testing in the `quarkus-rest` skill.

## Protobuf and gRPC

- Use proto3.
- Every enum has `UNSPECIFIED` as its `0` value.
- Prefix every enum value with the enum name in upper snake case:
```protobuf
enum ConnectionType {
  CONNECTION_TYPE_UNSPECIFIED = 0;
  CONNECTION_TYPE_INITIATOR = 1;
  CONNECTION_TYPE_ACCEPTOR = 2;
}
```

## Containerfiles

Follow the `containers` skill for Podman, file naming, Red Hat Hardened Images and registries. Quarkus-specific rules:

- Put Containerfiles at the **project root**. Delete the generated files under `src/main/docker/`; the root Containerfiles are the source of truth.
- Copy these templates from this skill's `templates/` folder to the project root, then adjust only what the project needs:

| Template               | Image  | Build first               | Build the image                                     |
| :---                   | :---   | :---                      | :---                                                |
| `Containerfile`        | JVM    | `./mvnw package`          | `podman build -t <image> .`                         |
| `Containerfile.native` | Native | `./mvnw package -Dnative` | `podman build -f Containerfile.native -t <image> .` |
| `.containerignore`     | Both   |                           |                                                     |

- JVM: base `registry.access.redhat.com/hi/openjdk:latest-runtime`. Copy the fast-jar layers separately so the library layer stays cacheable, and start with `java -jar` (the image has no `run-java.sh`).
- Native: base `registry.access.redhat.com/hi/core-runtime:latest`, which includes glibc. Do **not** use `hi/static` unless the binary is fully statically linked (`--static`). Add `-Dquarkus.native.container-build=true` when GraalVM is not installed locally.
- `.containerignore` must keep nested Quarkus outputs. A single `!target/quarkus-app/*` is not enough.

### Documenting the images
In the project README, document both flows: JVM `Containerfile` vs native `Containerfile.native`, matching image names on `podman build` and `podman run`.
