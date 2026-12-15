---
name: quarkus-quinoa
description: Full-stack Quarkus + Angular projects using Quinoa. Use when creating a Quarkus project with an Angular UI, adding an Angular UI to an existing Quarkus project, changing how the UI is built and served by Quarkus, or setting up dev login and UI routing tests.
---

Follow the `quarkus` skill for project conventions (configuration, dev services, persistence, Containerfiles).
Follow the `quarkus-rest` skill for the REST API the UI calls.
Follow the `angular` skill for the Angular code itself.

## Adding the UI

The Angular project always lives in `src/main/webui`.

```shell
./mvnw quarkus:add-extension -Dextensions="io.quarkiverse.quinoa:quarkus-quinoa"
NG_PROJECT_NAME=crm-ng
cd src/main
ng new --directory webui --skip-git --routing --style scss --ssr false --defaults $NG_PROJECT_NAME
cd webui
# Run the rest of the angular skill's Creating a Project steps here:
# ng-bootstrap, environments, angular-auth-oidc-client and the ng config loop. Skip its git commands.
cd ../../..
yq -i '.quarkus.quinoa.enable-spa-routing = true' src/main/resources/application.yaml
yq -i '.quarkus.quinoa.build-dir = "dist/'$NG_PROJECT_NAME'/browser"' src/main/resources/application.yaml
```

- Only the `ng new` line differs from the `angular` skill: `--directory webui` puts the project in `src/main/webui`, and `--skip-git` is there because the Quarkus project already owns the repository.
- The two `yq` commands are the only Quinoa configuration needed, as long as the project follows the `quarkus` skill's `quarkus.rest.path: /api`.

## Routing

- Quarkus serves both the API and the UI on port 8080. In dev mode, Quinoa starts the Angular dev server (port 4200) and proxies to it.
- `quarkus.rest.path: /api` is required. With the default REST root (`/`), every unmatched path goes to Quarkus REST, the `quarkus-rest` exception mappers answer it with a JSON 404, and Angular routes such as `/customers` never reach Quinoa.
- With the REST root at `/api`, Quinoa serves `index.html` for Angular routes, unknown `/api/...` paths still get the JSON `ErrorResponse` 404, and `/q/...` (health, OpenAPI) is unaffected.
- Don't set `quarkus.quinoa.ignored-path-prefixes`. Quinoa already ignores the REST root.

## Dev Login

Make the Keycloak dev service predictable so the Angular app can log in during `quarkus dev`:

1. Copy `templates/keycloak-realm.json` from this skill's folder to `dev/keycloak-realm.json` at the project root (outside `src/`, so it never ships in the jar). Rename the realm, client and roles for the project. It defines:
   - a public client (`crm-ng`) with PKCE, allowed to redirect to `http://localhost:8080/*` and `http://localhost:4200/*`
   - the `Roles` constants as realm roles
   - two dev users: `alice`/`alice` with every role and `bob`/`bob` with read only
2. Point the Keycloak dev service at it, and pin its port in `%dev` only:
   ```yaml
   quarkus:
     keycloak:
       devservices:
         realm-path: dev/keycloak-realm.json
         realm-name: crm

   "%dev":
     quarkus:
       keycloak:
         devservices:
           port: 8180
   ```
3. Point `src/main/webui/src/environments/environment.development.ts` at the dev realm:
   ```typescript
   export const environment = {
     oidc: {
       authority: 'http://localhost:8180/realms/crm',
       clientId: 'crm-ng',
     },
   };
   ```

- The dev client allows the password grant so you can get a token from the command line: `curl -d grant_type=password -d client_id=crm-ng -d username=alice -d password=alice http://localhost:8180/realms/crm/protocol/openid-connect/token`. Never enable it on a real client.
- `environment.ts` keeps the production authority. Production OIDC settings for the API come from `%prod` environment variables (see the `quarkus` skill).

## Security

- The UI and the API use the same OIDC provider. The UI signs in with a public OIDC client (no client secret) and sends the access token as a bearer token to the API, which checks roles with `@RolesAllowed` (see the `quarkus-rest` skill).

## Testing

- Quinoa is disabled in tests by default. Add `quarkus-quinoa-testing`. Quinoa is not in the Quarkus BOM, so move the version that `add-extension` wrote into a `quinoa.version` property in the pom and use it for both Quinoa dependencies:
  ```xml
  <dependency>
      <groupId>io.quarkiverse.quinoa</groupId>
      <artifactId>quarkus-quinoa-testing</artifactId>
      <version>${quinoa.version}</version>
      <scope>test</scope>
  </dependency>
  ```
- Copy `templates/SpaRoutingTest.java` into `src/test/java/.../ui/`. It enables Quinoa with `@TestProfile(QuinoaTestProfiles.Enable.class)` and checks that an Angular route serves `index.html` and an unknown `/api/...` path returns a JSON 404.
- Angular unit tests run with `ng test` inside `src/main/webui` (see the `angular` skill).
