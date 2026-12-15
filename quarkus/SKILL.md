---
name: quarkus
description: Quarkus project conventions. Use when creating or changing any Quarkus project, including extensions, application.yaml configuration and profiles, dev services, Panache entities, Flyway migrations and PostgreSQL schema, test data, tests, Protobuf/gRPC definitions, and Containerfiles.
---

Follow the `java` skill for general Java conventions (records, Optional, constructor injection, validation).
For REST endpoints and the Resource → Service → Repository layering, also follow the `quarkus-rest` skill.
Follow the `git` skill for secrets, README upkeep, `.yaml` naming and commits.

## Project Basics

- API projects listen on port 8080.
- Use dev services whenever running locally. Don't hand-configure a local database or OIDC server.
- Read secrets (passwords, client secrets, tokens) from environment variables in `%prod`.

## Extensions

Add extensions with Maven: `./mvnw quarkus:add-extension -Dextensions="<extension>"`.

| Extension                       | Purpose                                      |
| :---                            | :---                                         |
| `quarkus-config-yaml`           | `application.yaml` configuration             |
| `quarkus-hibernate-orm-panache` | Panache entities and repositories            |
| `quarkus-jdbc-postgresql`       | PostgreSQL driver and dev service            |
| `quarkus-flyway`                | Schema migrations                            |
| `quarkus-hibernate-validator`   | Bean Validation                              |
| `quarkus-oidc`                  | OIDC authentication and Keycloak dev service |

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
- Generate `equals`, `hashCode` and `toString`.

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

    // equals, hashCode, toString
}
```

## Database Schema (Flyway + PostgreSQL)

Use Flyway for all schema management. Migrations go in `src/main/resources/db/migration`.

- Table names are singular: `customer`, not `customers`. Exception: use `users` for a user table because `user` is a reserved word.
- The primary key is the entity root table name plus `_id`: `customer` has `customer_id`.
- Use `SERIAL` for primary keys and `INT` for foreign keys. Do not use UUID. Map these IDs to `Integer` in Java.
- Always restart the primary key sequence at `10000000` (8 digits).
- Use `TEXT` for alphanumeric data, not `VARCHAR`.
- Add `created_at` and `updated_at` where it makes sense.

```sql
CREATE TABLE customer (
    customer_id SERIAL PRIMARY KEY,
    name        TEXT      NOT NULL,
    created_at  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

ALTER SEQUENCE customer_customer_id_seq RESTART 10000000;
```

### Test data
- Put test data in `src/main/resources/db/testdata/V999__testdata.sql`.
- Use primary key values below the sequence start (for example `1`, `2`, `3`) so test rows are easy to find and delete.
- Only `%dev` and `%test` load `db/testdata`. `%prod` never does (see Configuration).

## Testing

Extensive tests are required, not optional.
- Use `@QuarkusTest`, backed by dev services and the `db/testdata` rows. Don't mock the database.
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
