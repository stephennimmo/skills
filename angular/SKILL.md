---
name: angular
description: Angular coding conventions. Use when creating an Angular project, or when writing, generating or reviewing any Angular code, including pages, shared components, modals, guards, services, interceptors, model interfaces, OIDC login and tests.
---

Do not apply Red Hat branding unless the user asks for it. When they do, follow the `red-hat-branding` skill.

## Creating a Project

```shell
NG_PROJECT_NAME=crm-ng
ng new --routing --style scss --ssr false --defaults $NG_PROJECT_NAME
cd "$NG_PROJECT_NAME"
ng add @ng-bootstrap/ng-bootstrap --skip-confirmation
ng generate environments
npm install angular-auth-oidc-client

# File and class suffixes for generated services, guards, interceptors and resolvers
for kv in "service type service" "guard typeSeparator ." "interceptor typeSeparator ." "resolver typeSeparator ."; do
  set -- $kv
  ng config "projects.$NG_PROJECT_NAME.schematics[\"@schematics/angular:$1\"].$2" "$3"
done

git add .
git commit -m 'chore: initialize angular project'
```

- Use the latest stable major release of Angular, the one Angular lists as Active (npm tag `latest`). In Angular, LTS means the previous major, which only gets security and regression fixes.
- Apps are zoneless (Angular's default). Do not add `zone.js`.
- The dev server runs on port 4200.
- Inside an existing Quarkus project using Quinoa, follow the `quarkus-quinoa` skill for where the project goes; it changes only the `ng new` line and skips the `git` commands.

## Coding Conventions

- Use ng-bootstrap components wherever possible: https://ng-bootstrap.github.io/#/components
- Use signals for all component state. With no zone.js, a plain field change does not update the view.
- Use `input()`, `output()` and `model()`, not the `@Input()`/`@Output()` decorators.
- Use the built-in control flow (`@if`, `@for` with `track`, `@switch`), not `*ngIf`/`*ngFor`.
- Use `inject()` rather than constructor injection. (This is the opposite of the Java convention.)
- Components are standalone (the default). Don't create NgModules.
- In a model interface, prefix the ID with the domain object name, never just `id`:
```typescript
export interface Account {
  accountId: number;
  name: string;
}
```

## Project Structure

| Kind             | Folder                 | Generate with                                      | File                    | Class                 |
| :---             | :---                   | :---                                               | :---                    | :---                  |
| Page component   | `src/app/pages`        | `ng g c pages/customer-list --type=page`           | `customer-list.page.ts` | `CustomerListPage`    |
| Shared component | `src/app/pages/shared` | `ng g c pages/shared/navbar --type=component`      | `navbar.component.ts`   | `NavbarComponent`     |
| Service          | `src/app/services`     | `ng g s services/customer`                         | `customer.service.ts`   | `CustomerService`     |
| Guard            | `src/app/guards`       | `ng g guard guards/admin`                          | `admin.guard.ts`        | `adminGuard` function |
| Interceptor      | `src/app/interceptors` | `ng g interceptor interceptors/error`              | `error.interceptor.ts`  | `errorInterceptor`    |
| Model interface  | `src/app/models`       | `ng g interface models/customer`                   | `customer.ts`           | `Customer`            |

- Always pass `--type=page` or `--type=component` when generating a component. Angular no longer adds a suffix by default.
- Service, guard, interceptor and resolver suffixes come from the schematic defaults set in Creating a Project. If a project lacks them, run that `ng config` loop.
- A modal component used by only one page goes in that page's folder.
- Shared components are ones used across pages, such as the navbar.

## Security

Authentication uses OIDC with [angular-auth-oidc-client](https://github.com/damienbod/angular-auth-oidc-client): authorization code flow with PKCE and a public client, so the app never has a client secret. Keycloak is the reference provider, but use only standard OIDC settings so any provider can be swapped in.

Put the provider settings in the environment files (`environment.ts` for production, `environment.development.ts` for `ng serve`):

```typescript
export const environment = {
  oidc: {
    authority: 'https://sso.example.com/realms/crm',
    clientId: 'crm-ng',
  },
};
```

Register auth and the bearer-token interceptor in `src/app/app.config.ts`:

```typescript
providers: [
  provideBrowserGlobalErrorListeners(),
  provideRouter(routes),
  provideHttpClient(withInterceptors([authInterceptor()])),
  provideAuth(
    {
      config: {
        authority: environment.oidc.authority,
        clientId: environment.oidc.clientId,
        redirectUrl: window.location.origin,
        postLogoutRedirectUri: window.location.origin,
        scope: 'openid profile email offline_access',
        responseType: 'code',
        silentRenew: true,
        useRefreshToken: true,
        secureRoutes: ['/api/'],
      },
    },
    withAppInitializerAuthCheck(),
  ),
],
```

- `authInterceptor()` attaches the access token only to requests matching `secureRoutes`. Keep it at `['/api/']` so tokens never go to third-party URLs.
- Protect routes with the library's `autoLoginPartialRoutesGuard`: `{ path: 'customers', component: CustomerListPage, canActivate: [autoLoginPartialRoutesGuard] }`.
- Read the user and tokens through `inject(OidcSecurityService)`. Write custom guards only for role checks.
- Follow the `git` skill for keeping secrets out of the repository.

## Testing

- Vitest is the test runner (Angular's default). Keep the generated `*.spec.ts` files next to the code they test.
- Run tests once with `ng test --watch=false`. Run them and `ng build` before committing.
