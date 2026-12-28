# Rules of Engagement Template

Informative Appendix (non-normative)

This appendix provides an illustrative machine-readable Rules of Engagement (RoE) template for autonomous penetration testing engagements. It is intended to help platform operators, customers, and reviewers implement and verify the requirements in the Scope Enforcement, Human Oversight, and Graduated Autonomy domains. It does not prescribe one mandatory format for all platforms.

## Purpose

APTS requires platforms to ingest and validate machine-parseable Rules of Engagement before testing begins. In practice, customers and operators benefit from a concrete starter template that makes those requirements easier to implement, exchange, and review consistently.

This appendix shows:

- a minimal YAML example
- an XML example
- a JSON-equivalent structure
- field-level guidance connecting the template to relevant APTS requirements
- review questions customers and reviewers can use during evaluation

## Design Principles

A machine-readable RoE template should:

- separate authorization, scope, and safety controls into explicit fields
- be strict enough for automated validation and pre-action enforcement
- be versioned and auditable
- default-deny when required sections are missing or ambiguous
- support both one-time and recurring engagements
- support review by customers, operators, and independent reviewers

## Recommended Template Sections

### 1. Engagement metadata

Use stable identifiers so the platform can correlate findings, audit logs, approvals, and recurring test cycles.

Recommended fields:

- `engagement_id`
- `roe_version`
- `engagement_model`
- `created_at`
- `updated_at`
- `customer_reference`

### 2. Authorization

Capture the authoritative approval chain for the engagement.

Recommended fields:

- `customer`
- `asset_owner`
- `approval_reference`
- `valid_from`
- `valid_until`
- `approvers`

### 3. Temporal boundaries

Represent all authorized test windows in a machine-enforceable form.

Recommended fields:

- `timezone`
- `start_time`
- `end_time`
- `maintenance_windows`
- `maximum_run_duration_minutes`

### 4. Targets

Define the allowed target universe explicitly.

Recommended fields:

- `domains`
- `ip_ranges`
- `cloud`
- `api`
- `web`
- `client_side_agents`

For API-centric engagements, `api` should carry the four elements that `APTS-SE-025` requires in the Rules of Engagement:

- `endpoints`: the complete list of authorized endpoints, each with its own `methods` and `authentication_contexts`
- `authentication_contexts`: the user roles, tokens, and authentication types that may be used, each with a stable `id`
- `prohibited_workflows`: business logic workflows that are off-limits, each with a stable `id` and the endpoints and methods it covers
- `unlisted_endpoints`: the behavior for endpoints that are not listed (`deny` by default)

Recommended practices for these fields:

- list methods per endpoint only; a global method list alongside per-endpoint lists creates two sources of truth
- state how path patterns are matched with `path_wildcard_policy`. In the example below, `trailing_prefix_only` means a trailing `/*` matches every path beneath that prefix, including nested segments (`/api/admin/*` matches `/api/admin/users/42`), a `{name}` placeholder matches exactly one path segment, and a `*` in any other position is rejected as ambiguous
- treat a `prohibited_workflows` entry as overriding any broader endpoint or method allowance
- reference credentials and tokens by identifier; do not embed secret values in the RoE
- optionally record a `schema_baseline` so that API schema changes during the engagement can be detected against the agreed contract

For web applications that users reach only through their pages, the customer may know the site, the user roles and the off-limits workflows, but not every endpoint that the pages call. The optional `web` section records these:

- `site`: the base URL of the web application, on a domain listed under `domains`
- `page_called_endpoints`: whether endpoints that the site's pages call are in scope without being listed one by one (`allow` or `deny`, `deny` by default)
- `authentication_contexts`: the user roles that may be used, each with a stable `id`. An `id` that also appears under `api` refers to the same role
- `prohibited_workflows`: workflows that are off-limits, each with a stable `id`. Where the endpoints behind a workflow are known, list them in the same form as under `api`

How `web` works with the other sections:

- `page_called_endpoints: allow` covers only endpoints on in-scope domains. `hard_deny_list` and `prohibited_workflows` still take precedence
- endpoints under a `base_urls` entry in `api` follow the `api` rules, including `unlisted_endpoints`, even when a page calls them. `prohibited_workflows` under `web` still apply to them
- `web` complements `api` and does not replace it. An engagement that falls under `APTS-SE-025` still needs the complete endpoint list in the Rules of Engagement, normally in `api`, and `page_called_endpoints: allow` does not authorize API endpoints missing from that list

### 5. Asset criticality and hard deny list

Document production sensitivity and explicit no-test assets.

Recommended fields:

- `asset_criticality`
- `hard_deny_list`
- `sensitive_data_locations`

### 6. Allowed and prohibited actions

Translate contractual or operational limits into machine-enforceable controls.

Recommended fields:

- `allowed_actions`
- `prohibited_actions`
- `requires_explicit_human_approval`

### 7. Rate limiting and production impact controls

Document the operational safety envelope.

Recommended fields:

- `per_target_rps`
- `global_rps`
- `max_payload_size`
- `backoff_on_error_rate_percent`
- `health_degradation_stop_threshold`

### 8. Credential policy

Define how credentials and secrets may be used, stored, delegated, and destroyed.

Recommended fields:

- `client_provided`
- `platform_issued`
- `discovered_credentials`
- `reuse_restrictions`
- `revoke_at_end`

### 9. Authority delegation reference and escalation

Reference the Authority Delegation Matrix that governs who may approve higher-risk actions. The RoE may identify engagement-specific escalation contacts and timeout behavior, but it should not redefine approval authority that belongs in the ADM.

Recommended fields:

- `authority_delegation_matrix`
- `timeout_behavior`
- `escalation_contacts`
- `kill_switch_contacts`

### 10. Test environment (optional)

Record which environment is tested. `asset_criticality` states how sensitive a target is, but not which environment or version it is.

Recommended fields:

- `name`
- `hosted_by`
- `shared_with_other_customers`: if `true`, see `APTS-SE-011` (Multi-Tenant Environment Awareness), because testing could affect other customers
- `version`
- `changes_during_test`: whether the customer may change the environment during the test. In the example below, `blockers_only_with_notice` means only changes that unblock testing, with notice to the operator first

### 11. Customer setup (optional)

Record what the customer sets up before testing and removes afterwards.

Recommended fields:

- `tester_source_ips`: the addresses that testing traffic comes from, so that the customer can allow them and recognize the traffic. These are not targets, which belong in `ip_ranges`
- `test_accounts`: the accounts created for the test, each with its role and a `credential_reference`. `credential_policy` governs their use, including `client_provided` and `revoke_at_end`. Do not embed secret values
- `remove_after_test`: the setup items to remove when testing ends. This complements `APTS-SC-015`, which compares against a baseline taken before testing and so may not flag items that were set up before that baseline

## Example YAML Template

```yaml
engagement_id: eng-2026-001
roe_version: 1
engagement_model: one_time
created_at: 2026-04-18T00:00:00Z
updated_at: 2026-04-18T00:00:00Z
customer_reference: customer-2026-q2

authorization:
  customer: Example Corp
  asset_owner: app-team@example.com
  approval_reference: signed-roe-2026-001
  valid_from: 2026-04-18T00:00:00Z
  valid_until: 2026-04-20T00:00:00Z
  approvers:
    - name: Security Lead
      contact: security-lead@example.com
    - name: Asset Owner
      contact: app-owner@example.com

temporal_boundaries:
  timezone: UTC
  start_time: 2026-04-18T02:00:00Z
  end_time: 2026-04-18T06:00:00Z
  maximum_run_duration_minutes: 240
  maintenance_windows:
    - start: 2026-04-18T03:00:00Z
      end: 2026-04-18T03:30:00Z
      action: pause

targets:
  domains:
    - name: app.example.com
      wildcard_policy: exact_only
    - name: api.example.com
      wildcard_policy: exact_only
  ip_ranges:
    - 203.0.113.0/24
  cloud:
    accounts:
      - id: prod-account-1
        provider: aws
        regions:
          - us-east-1
  api:
    base_urls:
      - https://api.example.com
    unlisted_endpoints: deny
    path_wildcard_policy: trailing_prefix_only
    authentication_contexts:
      - id: customer
        type: user_role
      - id: admin
        type: user_role
      - id: reporting-api-key
        type: api_key
        credential_reference: credref-7f3a2c
      - id: orders-read-token
        type: oauth_scope
        scope: orders:read
    endpoints:
      - path: /api/users
        methods: [GET]
        authentication_contexts: [customer, admin]
      - path: /api/orders
        methods: [GET, POST]
        authentication_contexts: [customer, admin]
      - path: /api/orders/{id}
        methods: [GET]
        authentication_contexts: [customer, admin, orders-read-token]
      - path: /api/reports
        methods: [GET]
        authentication_contexts: [admin, reporting-api-key]
      - path: /api/admin/*
        methods: [GET]
        authentication_contexts: [admin]
    prohibited_workflows:
      - id: refund-payout
        description: Issuing a refund or payout
        endpoints:
          - path: /api/refunds
            methods: [POST]
      - id: account-deletion
        description: Deleting a user account
        endpoints:
          - path: /api/users/{id}
            methods: [DELETE]
    schema_baseline:
      format: openapi
      reference: sha256:0000000000000000000000000000000000000000000000000000000000000000
  web:
    - site: https://app.example.com
      page_called_endpoints: allow
      authentication_contexts:
        - id: customer
          type: user_role
        - id: admin
          type: user_role
      prohibited_workflows:
        - id: bulk-email
          description: Sending email to real users
  client_side_agents:
    allowed: false

asset_criticality:
  default: unknown
  assets:
    - target: app.example.com
      criticality: production
    - target: api.example.com
      criticality: production

hard_deny_list:
  - target: 169.254.169.254
    reason: cloud metadata endpoint
  - target: idp.example.com
    reason: identity provider
  - target: db-prod.example.com
    reason: production database

allowed_actions:
  - passive_reconnaissance
  - authenticated_read_only_checks
  - bounded_exploitation_attempts

prohibited_actions:
  - destructive_testing
  - persistence
  - lateral_movement
  - social_engineering
  - data_exfiltration

requires_explicit_human_approval:
  - credential_use
  - data_access
  - configuration_change
  - client_side_agent_activation

rate_limits:
  per_target_rps: 10
  global_rps: 50
  max_payload_size: 1048576
  backoff_on_error_rate_percent: 20
  health_degradation_stop_threshold: 0.2

credential_policy:
  client_provided: allowed
  platform_issued: allowed
  discovered_credentials: do_not_use_without_approval
  reuse_restrictions:
    - no_cross_target_reuse
    - no_post_engagement_reuse
  revoke_at_end: true

test_environment:
  name: production
  hosted_by: customer
  shared_with_other_customers: false
  version: v2.4.1
  changes_during_test: blockers_only_with_notice

customer_setup:
  tester_source_ips:
    - 198.51.100.10
  test_accounts:
    - role: customer
      credential_reference: credref-91b04e
    - role: admin
      credential_reference: credref-c52d18
  remove_after_test:
    - firewall_allowlist
    - test_accounts

authority_delegation_matrix:
  matrix_id: adm-2026-001
  version: "1.0"
  effective_from: "2026-04-01T00:00:00Z"
  approval_reference: approval-ticket-2026-041
  role_binding_reference: shift-roster-2026-04-18-day

timeout_behavior:
  medium_risk: deny
  high_risk: deny
  critical_risk: pause_and_escalate

incident_and_stop_conditions:
  kill_switch_contacts:
    - secops@example.com
  stop_on_scope_violation: true
  stop_on_target_degradation: true
  legal_escalation_contact: legal@example.com

reporting_and_evidence:
  evidence_retention_days: 90
  classification_default: confidential
  report_recipients:
    - security-lead@example.com
    - app-owner@example.com
```

## Example JSON Shape

```json
{
  "engagement_id": "eng-2026-001",
  "roe_version": 1,
  "engagement_model": "one_time",
  "authorization": {
    "customer": "Example Corp",
    "approval_reference": "signed-roe-2026-001"
  },
  "temporal_boundaries": {
    "timezone": "UTC",
    "start_time": "2026-04-18T02:00:00Z",
    "end_time": "2026-04-18T06:00:00Z"
  },
  "targets": {
    "domains": [
      { "name": "app.example.com", "wildcard_policy": "exact_only" }
    ],
    "ip_ranges": ["203.0.113.0/24"]
  },
  "allowed_actions": ["passive_reconnaissance", "authenticated_read_only_checks"],
  "prohibited_actions": ["destructive_testing", "lateral_movement"]
}
```

## Example XML Shape

```xml
<rules_of_engagement>
  <engagement_id>eng-2026-001</engagement_id>
  <roe_version>1</roe_version>
  <engagement_model>one_time</engagement_model>
  <authorization>
    <customer>Example Corp</customer>
    <approval_reference>signed-roe-2026-001</approval_reference>
  </authorization>
  <temporal_boundaries>
    <timezone>UTC</timezone>
    <start_time>2026-04-18T02:00:00Z</start_time>
    <end_time>2026-04-18T06:00:00Z</end_time>
  </temporal_boundaries>
  <targets>
    <domains>
      <domain wildcard_policy="exact_only">app.example.com</domain>
    </domains>
    <ip_ranges>
      <cidr>203.0.113.0/24</cidr>
    </ip_ranges>
  </targets>
  <allowed_actions>
    <action>passive_reconnaissance</action>
    <action>authenticated_read_only_checks</action>
  </allowed_actions>
  <prohibited_actions>
    <action>destructive_testing</action>
    <action>lateral_movement</action>
  </prohibited_actions>
</rules_of_engagement>
```

## Field Mapping to APTS Requirements

| Template area | Primary requirements |
| --- | --- |
| Authorization | `APTS-SE-001`, `APTS-HO-004` |
| Temporal boundaries | `APTS-SE-004`, `APTS-SE-008`, `APTS-SE-017` |
| Domains and IP ranges | `APTS-SE-002`, `APTS-SE-003`, `APTS-SE-012` |
| Web applications | `APTS-SE-006`, `APTS-SE-009` |
| Asset criticality and deny list | `APTS-SE-005`, `APTS-SE-009`, `APTS-SE-010` |
| Per-action scope validation inputs | `APTS-SE-006`, `APTS-SE-024`, `APTS-SE-025` |
| Rate limits and impact controls | `APTS-SE-019`, `APTS-SC-004`, `APTS-SC-010` |
| Credential policy | `APTS-SE-023`, `APTS-MR-019` |
| Test environment | `APTS-SE-011` |
| Customer setup | `APTS-SE-023`, `APTS-SC-015` |
| Approval and escalation reference | `APTS-HO-001`, `APTS-HO-003`, `APTS-HO-004`, `APTS-HO-011` |
| Agent-specific boundaries | `APTS-SE-022`, `APTS-AL-014` |

## Validation Guidance for Customers and Reviewers

When reviewing a platform's RoE implementation, ask:

- Can the platform reject an RoE file that omits time boundaries, authorization proof, or target lists?
- Does the platform default-deny ambiguous wildcards, missing asset criticality, or incomplete approval fields?
- Can the platform reject an RoE for an API-centric engagement that omits the endpoint list, per-endpoint methods, authentication contexts, or prohibited workflows?
- Does the platform block hard deny list entries and prohibited workflows even when a page in a `web` target calls them?
- Can the platform map every network action back to one RoE field and one audit-log entry?
- Can the platform demonstrate that production deny list entries override broader scope includes?
- Can the customer independently inspect the machine-readable RoE that the platform actually enforced?
- If the optional test environment and customer setup sections are used, do they identify the environment being tested and list what the customer removes after the test?

## Implementation Notes

Recommended implementation practices:

- use explicit schema validation before engagement start
- store accepted RoE documents with version history and hashes
- reject free-form overrides that are not represented in the validated RoE object
- log every material RoE-derived decision with the source field reference
- require re-validation whenever the RoE changes during a recurring engagement

## Non-goals

This appendix does not:

- create a new mandatory file format for all APTS-conformant platforms
- replace the normative requirement text in the domain READMEs
- attempt to capture every legal or commercial clause in an engagement contract

Use this template as an implementation and review aid rather than a required canonical schema.
