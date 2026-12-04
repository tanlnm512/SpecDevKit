# Security review rubric (`SEC-01` .. `SEC-11`)

Lens: `security`. Trace untrusted data from entry → transformation →
sink. Cite the exact rule id (`SEC-01` .. `SEC-11`) in every finding
line and quote the deciding lines under `## Evidence`. A vulnerability
without a demonstrable reachable path is speculation — do not file it.

## SEC-01 — Untrusted input crossing a trust boundary
- **Trace**: Identify every entry point touched (HTTP/RPC handlers, CLI
  args, env vars, files, sockets, webhooks, queue messages, user
  identifiers) and trace each value to where it is validated or used.
- **Demonstrate**: Show the path from untrusted input to a sensitive
  parse, lookup, or state mutation with missing schema, type, or bounds
  validation.
- **Out of scope**: Hardcoded constants or values already validated at
  an upstream boundary verified in code.

## SEC-02 — Command, argument, and shell injection
- **Trace**: Follow externally controlled or derived strings into
  subprocess invocations, shell strings (`shell=True`, `sh -c`,
  backticks), argument vectors (including `-`-prefixed flag injection),
  and child environment variables.
- **Demonstrate**: Quote the entry → interpolation/passing → execution
  sink showing how crafted input alters the command or flags.
- **Out of scope**: Fixed argv lists with literal commands and `--`
  argument separation where untrusted values cannot be parsed as flags.

## SEC-03 — SQL, query, and expression injection
- **Trace**: Follow untrusted values into SQL, NoSQL, LDAP, GraphQL,
  search filters, or dynamic query builders.
- **Demonstrate**: Show string interpolation/concatenation or
  unvalidated column/operator injection reaching a query execution
  sink.
- **Out of scope**: Parameterized queries using driver bind parameters
  and allow-listed identifiers.

## SEC-04 — Path traversal and unsafe file operations
- **Trace**: Follow externally influenced filenames, archive entries,
  or paths into file reads, writes, deletes, extracts, or symlink
  resolution.
- **Demonstrate**: Show a concrete input (`../`, absolute path,
  symlink escape, or predictable temp file) that accesses or overwrites
  outside the intended directory.
- **Out of scope**: Paths canonicalized and verified to stay within the
  intended root before I/O.

## SEC-05 — Template, XSS, header, and redirect injection
- **Trace**: Follow untrusted strings into HTML/DOM sinks
  (`innerHTML`, `dangerouslySetInnerHTML`, raw template blocks), format
  strings, HTTP response headers, and redirect targets.
- **Demonstrate**: Quote the unescaped render sink, CRLF header sink,
  or unvalidated redirect target reachable from attacker-controlled
  data.
- **Out of scope**: Auto-escaped text nodes or redirects restricted to
  validated same-origin / allow-listed URLs.

## SEC-06 — Authentication and session weaknesses
- **Trace**: Inspect login, credential verification, token/JWT parsing,
  session creation/invalidation, and reset flows touched by the diff.
- **Demonstrate**: Show missing signature/expiry/audience validation,
  non-constant-time secret comparison on an exposed endpoint, session
  fixation, or widened token scope/lifetime.
- **Out of scope**: Pre-existing auth infrastructure untouched and
  unweakened by the diff.

## SEC-07 — Authorization, IDOR, and privilege boundaries
- **Trace**: Check every new or changed endpoint, command, or resource
  query for authentication and caller ownership/role enforcement.
- **Demonstrate**: Show a reachable path where a caller reads, mutates,
  or deletes another user's/tenant's resource (IDOR) or invokes a
  privileged action without an authz check.
- **Out of scope**: Endpoints explicitly designated public and
  unauthenticated in `spec.md`.

## SEC-08 — Secrets, credentials, and sensitive data exposure
- **Trace**: Scan code, config, logs, error messages, URLs, and client
  bundles for keys, tokens, passwords, private material, and PII.
- **Demonstrate**: Cite `path:line` where a secret is hardcoded, logged,
  returned in an error, stored unhashed, or sent in cleartext. Never
  copy the raw secret value into the finding — name the variable or
  location instead.
- **Out of scope**: Clearly synthetic test fixtures (e.g.
  `test-dummy-token`) confined to test files and never used externally.

## SEC-09 — Unsafe deserialization and untrusted object shapes
- **Trace**: Inspect native deserializers (`pickle`, `yaml.load`,
  `marshal`, `eval`, `new Function`) and deep-merge / dynamic property
  assignment on external payloads.
- **Demonstrate**: Show untrusted bytes or JSON reaching an unsafe
  loader or allowing prototype/attribute pollution (`__proto__`,
  `constructor`, `__class__`).
- **Out of scope**: Safe parsers (`json.loads`, `yaml.safe_load`) feeding
  explicitly allow-listed fields.

## SEC-10 — Destructive operations and weakened permissions
- **Trace**: Inspect `chmod`/`umask`, file ownership, TLS/CORS/CSP
  settings, and delete/drop/overwrite/force operations in the diff.
- **Demonstrate**: Show weakened security policy (world-writable files,
  `verify=False`, wildcard CORS with credentials) or a destructive
  operation reachable without scoping, guard, or required confirmation.
- **Out of scope**: Cleanup scoped strictly to a process's own private
  temporary workspace.

## SEC-11 — Dependency, SSRF, and resource-exhaustion exposure
- **Trace**: Inspect package manifests/lockfiles, Dockerfiles, outbound
  HTTP fetches driven by user URLs, upload/body limits, and regexes
  applied to untrusted input.
- **Demonstrate**: Show an unvalidated outbound URL fetch (SSRF to
  internal/metadata hosts), catastrophic backtracking regex (ReDoS) on
  untrusted input, unbounded read/zip-bomb expansion, or unsafe
  supply-chain addition.
- **Out of scope**: Routine dependency updates explicitly authorized by
  an `upgrade` spec with no new exposure.
