---
name: quarkus-rest
description: Quarkus REST API conventions. Use when adding or changing a REST endpoint or feature in a Quarkus project, including Resource/Service/Repository classes, package layout, request/response/domain records, pagination, error responses and exception mappers, OpenAPI annotations, @RolesAllowed and OIDC security, and endpoint tests.
---

Follow the `java` skill for general Java conventions (records, Optional, constructor injection, validation).
Follow the `quarkus` skill for project conventions (configuration, dev services, Panache entities, Flyway schema, Containerfiles).

## Worked Example

This skill's `templates/` folder holds a complete, tested subject. Read it before writing a new subject and copy its shape, renaming `Customer`/`customer` and the package:

| Template               | Goes to                                                                                         |
| :---                   | :---                                                                                            |
| `templates/customer/`  | `com.example.${project_name}.${subject}`, plus its migration, test data and validation messages |
| `templates/error/`     | `com.example.${project_name}.error` (once per project)                                          |
| `templates/Roles.java` | `com.example.${project_name}.security` (once per project)                                       |

`templates/customer/CustomerResourceTest.java` is the reference for endpoint tests.

## Layering: Resource → Service → Repository

Every REST feature is built in three layers. Dependencies point one way only: Resource → Service → Repository. No layer skips a level or calls upward.

### Packages

Package by domain subject, not by layer. All three layers for a subject live together in one package: `com.example.${project_name}.${subject}`. There are no `api`, `service` or `repository` packages. The only shared packages are `error` and `security`.

For a `customerapi` project, the `com.example.customerapi.customer` package contains:

| Class                 | Layer      | Kind                                              | Public methods consume/produce |
| :---                  | :---       | :---                                              | :---                           |
| `CustomerResource`    | Resource   | Resource class                                    | Request and Response records   |
| `NewCustomerRequest`  | Resource   | Request record for creating (`POST`)              |                                |
| `EditCustomerRequest` | Resource   | Request record for updating (`PUT`)               |                                |
| `CustomerResponse`    | Resource   | Response record                                   |                                |
| `CustomerService`     | Service    | Service class                                     | Domain records only            |
| `Customer`            | Service    | Domain record (just the noun, no `Domain` suffix) |                                |
| `CustomerRepository`  | Repository | Repository class                                  | Entity classes only            |
| `CustomerEntity`      | Repository | Panache entity                                    |                                |

Because the layers share a package, package boundaries don't enforce the layering. The class roles and the dependency rules below do: a Resource never touches `CustomerRepository` or `CustomerEntity`, even though they are visible.

Generated IDs are named after the entity, never just `id`: `Customer` has `customerId`, `Bill` has `billId`. Use the same name in domain, Request and Response records. (Entity and column naming is in the `quarkus` skill.)

### Resource (`*Resource`)
Owns the HTTP contract and nothing else.
- Annotated with `@Path`, uses Quarkus REST (extensions `quarkus-rest-jackson`, `quarkus-smallrye-openapi`).
- The REST root is `/api` (`quarkus.rest.path: /api`, set in the `quarkus` skill's configuration). Version every resource in its `@Path`: `@Path("/v1/customers")` is served at `/api/v1/customers`. Never repeat `/api` in `@Path`.
- Accepts Request records and returns Response records only. Never exposes domain records or entities in the API.
- Uses a separate Request record per operation: `NewCustomerRequest` for create, `EditCustomerRequest` for update. The ID comes from the path, never from the request body.
- Validates input with `@Valid` and Bean Validation annotations on the Request record, and on query parameters.
- Converts Request → domain with `request.toDomain()` (`request.toDomain(customerId)` for edits) and domain → Response with `CustomerResponse.from(customer)`:
```java
public record NewCustomerRequest(
        @NotBlank(message = "{customer.name.required}") String name,
        @NotBlank(message = "{customer.email.required}") @Email(message = "{customer.email.invalid}") String email) {

    public Customer toDomain() {
        return new Customer(null, name, email);
    }
}

public record CustomerResponse(Integer customerId, String name, String email) {

    public static CustomerResponse from(Customer customer) {
        return new CustomerResponse(customer.customerId(), customer.name(), customer.email());
    }
}
```
- Always returns `jakarta.ws.rs.core.Response` with the correct status: 200, 201 + `Location` on create, 204 on delete, 404 when not found. A missing record comes back from the Service as an empty `Optional` (or `false` from delete); the Resource turns it into 404. Don't throw `NotFoundException` for it.
- List endpoints page with `pageIndex` (default `0`, `@Min(0)`) and `pageSize` (default `20`, `@Min(1) @Max(100)`) query parameters and return a plain JSON array.
- Documents every endpoint with OpenAPI. Use `@APIResponse` for each response code. Declare 400 responses with `content = @Content(schema = @Schema(implementation = ErrorResponse.class))`.
- Puts `@RolesAllowed` on each method, never on the class.
- Injects Services only. MUST NOT inject a Repository or `EntityManager`.
- Contains no business logic, no `@Transactional`.

### Service (`*Service`)
Owns business logic and transactions.
- `@ApplicationScoped`. Put `@Transactional` on service methods that write.
- Public methods consume and return Domain records only. Never return entities.
- Converts entity → domain in a `private static Customer toDomain(CustomerEntity entity)` method, and copies domain fields onto entities when writing.
- Injects Repositories only. The service layer is the only way to reach data access.

### Repository (`*Repository`)
Owns data access.
- Use the Panache repository pattern, not active record: `@ApplicationScoped` classes implementing `PanacheRepositoryBase<CustomerEntity, Integer>`.
- Public methods consume and return Entity classes only.
- Entity and schema rules are in the `quarkus` skill.

## Error Responses

Every error uses one body, `ErrorResponse`, following [REST API error modeling with Quarkus](https://stephennimmo.com/2025/01/31/rest-api-error-modeling-with-quarkus/):

```json
{
  "errorId": null,
  "errorMessages": [
    { "path": "create.request.name", "message": "Name is required" }
  ]
}
```

- **Expected errors (4xx):** one or more messages, with `path` set when a field is at fault, and `errorId` null. Log at debug; never alert.
- **Unexpected errors (5xx):** exactly one generic message and a UUID `errorId`. Log the full exception at error level with the same `errorId` so a user can quote it in a support ticket. Never leak exception details to the client.

Copy `templates/error/` into the project's `error` package. Don't write other exception mappers without a reason.

| Mapper                               | Handles                                                  | Response                                                            |
| :---                                 | :---                                                     | :---                                                                |
| `ConstraintViolationExceptionMapper` | Bean Validation failures                                 | 400, one message per violation with its path                        |
| `WebApplicationExceptionMapper`      | Framework errors: malformed JSON, unknown path, 405, 415 | Original status and headers, reason as message (5xx: as unexpected) |
| `ThrowableMapper`                    | Anything else                                            | 500, generic message and `errorId`                                  |

`WebApplicationExceptionMapper` is required alongside the catch-all. Without it, `ThrowableMapper` turns a malformed body, an unsupported method or a wrong content type into a 500 and logs it as an unexpected error.

These classes are copied into each project for now. When a shared common jar is published, depend on it instead and delete the copies.

## Security

- Authentication and authorization use OIDC with JWT bearer tokens (`quarkus-oidc`).
- Keycloak is the reference provider, but stay provider-agnostic: only standard OIDC configuration, no Keycloak-specific APIs or extensions, so any OIDC provider can be swapped in.
- Define roles as `String` constants in an interface named `Roles` (see `templates/Roles.java`), and use those constants in `@RolesAllowed` instead of string literals.
- `Roles` is shared by every subject, so it lives in the `security` package (`com.example.${project_name}.security`), not in a subject package.

## Testing

Extensive tests for every API endpoint are required, not optional.
- Add the test dependencies. They are not extensions, so `quarkus:add-extension` won't add them:
```xml
<dependency>
    <groupId>io.quarkus</groupId>
    <artifactId>quarkus-test-security</artifactId>
    <scope>test</scope>
</dependency>
<dependency>
    <groupId>io.rest-assured</groupId>
    <artifactId>rest-assured</artifactId>
    <scope>test</scope>
</dependency>
```
- Use `@QuarkusTest` with REST Assured against the real HTTP endpoints, backed by dev services and the `db/testdata` rows.
- Use `@TestSecurity(user = "...", roles = Roles.CRM_READ)` to run as a user with specific roles.
- Cover the success path and every error state declared with `@APIResponse`, and assert the `ErrorResponse` body (`errorId` null, the expected `errorMessages.path` values).
- Cover security: unauthenticated requests (401) and requests without the required role (403).
- Cover framework errors once per project: malformed JSON (400), unsupported method (405), wrong content type (415), unknown path (404).
