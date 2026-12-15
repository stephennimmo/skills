---
name: java
description: Java coding conventions. Use when writing, generating or reviewing any Java code, including choosing the JDK version and build tool, designing DTOs and return types, wiring dependencies, Bean Validation, logging, exceptions, formatting and test naming.
---

## General

- Use the latest LTS release for all new code: currently **Java 25** (the next LTS, Java 29, is due in September 2027). Set it with `<maven.compiler.release>25</maven.compiler.release>`. A newer non-LTS JDK can build it.
- Maven is the build tool. Always run it through the wrapper (`./mvnw`), never a system `mvn`.
- Use records as DTOs everywhere possible.
- Return `Optional` for any nullable return type.
- Always use constructor injection, never field injection with `@Inject`:
```java
private final CompanyRepository companyRepository;

public CompanyService(CompanyRepository companyRepository) {
    this.companyRepository = companyRepository;
}
```

## Validation

- Use Hibernate Validator. Put `@Valid` on all appropriate service layer and repository layer method signatures.
- Store validation messages in `src/main/resources/ValidationMessages.properties`, and reference them from the constraint annotations instead of hard-coding message text.

## Logging

- Use JBoss Logging with one logger per class. It is built into Quarkus and works outside it (`org.jboss.logging:jboss-logging`):
```java
private static final Logger LOG = Logger.getLogger(CustomerService.class);
```
- Use the format methods (`LOG.debugf("Created customer %d", customerId)`), never string concatenation.
- Pass the exception as the first argument when logging one: `LOG.errorf(e, "Import failed, errorId=%s", errorId)`. Never log only `e.getMessage()`.
- Levels: `error` for unexpected failures someone must look at, `warn` for recoverable problems, `info` for rare lifecycle events, `debug` for expected client errors and diagnostics.
- Never log secrets, tokens or full request bodies. Never use `System.out` or `printStackTrace()`.

## Exceptions

- Don't use exceptions for expected outcomes. A missing record is an empty `Optional`, not an exception.
- Never swallow an exception. Either handle it, or rethrow it wrapped with the original as the cause: `throw new ImportFailedException("Could not read " + path, e)`.
- Catch the most specific type you can handle. Catch `Exception` or `Throwable` only at a boundary that turns it into a response or a log entry (for example the `quarkus-rest` exception mappers).
- Custom exceptions extend `RuntimeException`, end in `Exception`, and live in the package of the subject that throws them.
- Wrap checked exceptions in a custom unchecked exception instead of adding `throws` clauses across layers.

## Formatting

- Commit an `.editorconfig` at the project root: copy `templates/.editorconfig` from this skill's folder. It sets UTF-8, LF line endings, a final newline, 4-space indentation for Java and 2 spaces for YAML, JSON and web files.
- Follow the IDE's default Java style within those settings. Don't add a formatter plugin to the build.
- No wildcard imports. Remove unused imports.

## Tests

- Use JUnit 5. Name test classes after the class under test plus `Test`: `CustomerResourceTest`, `CustomerServiceTest`.
- Name test methods in camelCase after the behavior, without a `test` prefix: `createReturns400WhenInvalid`, `deleteReturns404WhenMissing`.
- Test methods and classes are package-private (no `public`).
- One behavior per test. Arrange the data, call once, then assert.
