-- Starting schema specification. Validate on isolated PostgreSQL before use.
-- Do not apply to an existing database without a migration/recovery plan.
BEGIN;
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE users (
 id uuid PRIMARY KEY, telegram_id bigint NOT NULL UNIQUE,
 created_at timestamptz NOT NULL DEFAULT now(), deleted_at timestamptz
);
CREATE TABLE plans (
 id uuid PRIMARY KEY, code text NOT NULL CHECK (code IN ('vpn','vpn_plus')),
 version integer NOT NULL CHECK(version>0), duration_seconds bigint NOT NULL CHECK(duration_seconds>0),
 amount_units bigint NOT NULL CHECK(amount_units>0), currency text NOT NULL CHECK(currency='XTR'),
 device_limit integer NOT NULL CHECK(device_limit>0), active boolean NOT NULL DEFAULT false,
 UNIQUE(code,version)
);
CREATE TABLE nodes (
 id uuid PRIMARY KEY, name text NOT NULL UNIQUE,
 node_group text NOT NULL CHECK(node_group IN ('vpn','vpn_plus')),
 failure_domain text NOT NULL, endpoint_secret_ref text NOT NULL,
 state text NOT NULL DEFAULT 'unknown' CHECK(state IN ('healthy','degraded','failed','unknown','maintenance')),
 fencing_counter bigint NOT NULL DEFAULT 0 CHECK(fencing_counter>=0)
);
CREATE TABLE plan_groups (
 plan_id uuid NOT NULL REFERENCES plans(id), node_group text NOT NULL CHECK(node_group IN ('vpn','vpn_plus')),
 PRIMARY KEY(plan_id,node_group)
);
CREATE TABLE subscriptions (
 id uuid PRIMARY KEY, user_id uuid NOT NULL UNIQUE REFERENCES users(id), plan_id uuid NOT NULL REFERENCES plans(id),
 status text NOT NULL CHECK(status IN ('pending','awaiting_provisioning','active','degraded','expired','revoked')),
 activated_at timestamptz, expires_at timestamptz, token_hash text NOT NULL UNIQUE, token_secret_ref text NOT NULL,
 revision bigint NOT NULL DEFAULT 1 CHECK(revision>0), revoked_at timestamptz,
 UNIQUE(id,user_id), CHECK(expires_at IS NULL OR activated_at IS NULL OR expires_at>activated_at)
);
CREATE TABLE orders (
 id uuid PRIMARY KEY, user_id uuid NOT NULL REFERENCES users(id), plan_id uuid NOT NULL REFERENCES plans(id),
 invoice_payload_hash text NOT NULL UNIQUE, amount_units bigint NOT NULL CHECK(amount_units>0),
 currency text NOT NULL CHECK(currency='XTR'), duration_seconds bigint NOT NULL CHECK(duration_seconds>0),
 state text NOT NULL CHECK(state IN ('created','checkout','paid','provisioning','fulfilled','cancelled','refund_pending','refunded')),
 created_at timestamptz NOT NULL DEFAULT now(), paid_at timestamptz,
 UNIQUE(id,user_id,plan_id)
);
CREATE TABLE payments (
 id uuid PRIMARY KEY, order_id uuid NOT NULL REFERENCES orders(id), provider text NOT NULL,
 provider_charge_id text NOT NULL, amount_units bigint NOT NULL CHECK(amount_units>0), currency text NOT NULL,
 status text NOT NULL CHECK(status IN ('confirmed','unapplied','refund_pending','refunded')),
 confirmed_at timestamptz NOT NULL, UNIQUE(provider,provider_charge_id), UNIQUE(id,order_id), UNIQUE(id,amount_units)
);
-- Multiple genuine charges for one order are retained, not dropped by deduplication.
CREATE TABLE payment_allocations (
 payment_id uuid PRIMARY KEY REFERENCES payments(id), order_id uuid NOT NULL UNIQUE REFERENCES orders(id),
 allocated_at timestamptz NOT NULL DEFAULT now(), UNIQUE(payment_id,order_id),
 FOREIGN KEY(payment_id,order_id) REFERENCES payments(id,order_id)
);
CREATE TABLE subscription_grants (
 id uuid PRIMARY KEY, subscription_id uuid NOT NULL REFERENCES subscriptions(id),
 order_id uuid NOT NULL UNIQUE REFERENCES orders(id), payment_id uuid NOT NULL UNIQUE REFERENCES payment_allocations(payment_id),
 user_id uuid NOT NULL, plan_id uuid NOT NULL,
 duration_seconds bigint NOT NULL CHECK(duration_seconds>0), applied_at timestamptz,
 delivery_status text NOT NULL DEFAULT 'allocated' CHECK(delivery_status IN ('allocated','provisioning','delivered','degraded')),
 grant_status text NOT NULL DEFAULT 'valid' CHECK(grant_status IN ('valid','cancelled_by_refund')),
 original_period_start timestamptz NOT NULL, original_period_end timestamptz NOT NULL,
 period_start timestamptz NOT NULL, period_end timestamptz NOT NULL,
 FOREIGN KEY(subscription_id,user_id) REFERENCES subscriptions(id,user_id),
 FOREIGN KEY(order_id,user_id,plan_id) REFERENCES orders(id,user_id,plan_id),
 FOREIGN KEY(payment_id,order_id) REFERENCES payment_allocations(payment_id,order_id),
 CHECK(original_period_end>original_period_start), CHECK(period_end>period_start)
);
CREATE TABLE refunds (
 id uuid PRIMARY KEY, payment_id uuid NOT NULL UNIQUE REFERENCES payments(id), idempotency_key text NOT NULL UNIQUE,
 amount_units bigint NOT NULL CHECK(amount_units>0),
 status text NOT NULL CHECK(status IN ('requested','processing','refunded','failed')),
 provider_refund_id text, created_at timestamptz NOT NULL DEFAULT now(), completed_at timestamptz,
 FOREIGN KEY(payment_id,amount_units) REFERENCES payments(id,amount_units)
);
CREATE TABLE grant_events (
 id uuid PRIMARY KEY, subscription_id uuid NOT NULL REFERENCES subscriptions(id),
 grant_id uuid REFERENCES subscription_grants(id), refund_id uuid UNIQUE REFERENCES refunds(id),
 business_key text NOT NULL UNIQUE, kind text NOT NULL CHECK(kind IN ('refund_cancel','reproject_periods','delivery_compensation')),
 redacted_delta jsonb NOT NULL, created_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE devices (
 id uuid PRIMARY KEY, subscription_id uuid NOT NULL REFERENCES subscriptions(id),
 client_label text NOT NULL, identity_hash text, revoked_at timestamptz, created_at timestamptz NOT NULL DEFAULT now(),
 UNIQUE(id,subscription_id)
);
CREATE TABLE access_credentials (
 id uuid PRIMARY KEY, subscription_id uuid NOT NULL REFERENCES subscriptions(id), device_id uuid REFERENCES devices(id),
 secret_ref text NOT NULL, revision bigint NOT NULL CHECK(revision>0), revoked_at timestamptz,
 UNIQUE(id,subscription_id), FOREIGN KEY(device_id,subscription_id) REFERENCES devices(id,subscription_id)
);
CREATE TABLE entitlements (
 subscription_id uuid NOT NULL REFERENCES subscriptions(id), node_id uuid NOT NULL REFERENCES nodes(id),
 credential_id uuid NOT NULL REFERENCES access_credentials(id), desired_version bigint NOT NULL CHECK(desired_version>0),
 applied_version bigint NOT NULL DEFAULT 0 CHECK(applied_version>=0), valid_from timestamptz NOT NULL,
 valid_until timestamptz NOT NULL, authorization_lease_until timestamptz NOT NULL, revoked_at timestamptz,
 PRIMARY KEY(credential_id,node_id),
 FOREIGN KEY(credential_id,subscription_id) REFERENCES access_credentials(id,subscription_id),
 CHECK(valid_until>valid_from)
);
CREATE TABLE node_state (
 node_id uuid PRIMARY KEY REFERENCES nodes(id), template_hash text NOT NULL,
 template_revision bigint NOT NULL CHECK(template_revision>0), entitlements_revision bigint NOT NULL DEFAULT 0,
 observed_control_epoch bigint NOT NULL CHECK(observed_control_epoch>0), observed_at timestamptz NOT NULL
);
CREATE TABLE outbox (
 id uuid PRIMARY KEY, business_key text NOT NULL UNIQUE, kind text NOT NULL, payload jsonb NOT NULL,
 state text NOT NULL DEFAULT 'pending' CHECK(state IN ('pending','leased','done','dead')),
 attempts integer NOT NULL DEFAULT 0 CHECK(attempts>=0), available_at timestamptz NOT NULL DEFAULT now(),
 lease_until timestamptz, leased_by text, last_error_code text, created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX outbox_pending ON outbox(available_at) WHERE state IN ('pending','leased');
CREATE TABLE probe_events (
 event_id uuid PRIMARY KEY, node_id uuid NOT NULL REFERENCES nodes(id), probe_id text NOT NULL,
 occurred_at timestamptz NOT NULL, received_at timestamptz NOT NULL DEFAULT now(),
 scope jsonb NOT NULL, status text NOT NULL CHECK(status IN ('healthy','failed','unknown')),
 measurements jsonb NOT NULL, authenticated_key_id text NOT NULL
);
CREATE INDEX probe_events_node_time ON probe_events(node_id,occurred_at DESC);
CREATE TABLE incidents (
 id uuid PRIMARY KEY, node_id uuid NOT NULL REFERENCES nodes(id), correlation_key text NOT NULL,
 scope jsonb NOT NULL, status text NOT NULL CHECK(status IN ('suspect','confirmed','investigating','recovered','escalated')),
 opened_at timestamptz NOT NULL DEFAULT now(), closed_at timestamptz
);
CREATE UNIQUE INDEX incidents_one_open ON incidents(correlation_key) WHERE closed_at IS NULL;
CREATE TABLE config_revisions (
 id uuid PRIMARY KEY, node_id uuid NOT NULL REFERENCES nodes(id), revision bigint NOT NULL CHECK(revision>0),
 template_hash text NOT NULL, encrypted_artifact_ref text NOT NULL, created_at timestamptz NOT NULL DEFAULT now(),
 UNIQUE(node_id,revision)
);
CREATE TABLE knowledge_sources (
 id uuid PRIMARY KEY, url text NOT NULL, repository text, pinned_commit text,
 license_id text, license_url text, content_hash text,
 status text NOT NULL CHECK(status IN ('discovered','license_checked','imported','reviewed','revoked')),
 fetched_at timestamptz, UNIQUE(url,pinned_commit)
);
CREATE TABLE knowledge_chunks (
 id uuid PRIMARY KEY, source_id uuid NOT NULL REFERENCES knowledge_sources(id), body text NOT NULL,
 tags jsonb NOT NULL DEFAULT '{}', text_index tsvector, embedding vector,
 embedding_model text, embedding_dimensions integer, content_hash text NOT NULL,
 CHECK(embedding IS NULL OR (embedding_model IS NOT NULL AND embedding_dimensions IS NOT NULL AND embedding_dimensions>0))
);
-- Choose the model/dimensions and migration before creating an ANN vector index.
CREATE INDEX knowledge_text_idx ON knowledge_chunks USING gin(text_index);
CREATE TABLE runbooks (
 id text NOT NULL, version integer NOT NULL CHECK(version>0), source_id uuid REFERENCES knowledge_sources(id),
 status text NOT NULL CHECK(status IN ('draft','reviewed','staged_tested','approved','expired','revoked')),
 risk_class text NOT NULL CHECK(risk_class IN ('R0','R1','R2','R3')), content_hash text NOT NULL,
 recipe jsonb NOT NULL, tested_at timestamptz, valid_until timestamptz, evidence_refs jsonb NOT NULL DEFAULT '[]',
 PRIMARY KEY(id,version), CHECK(status<>'approved' OR (tested_at IS NOT NULL AND valid_until IS NOT NULL))
);
CREATE TABLE runbook_sources (
 runbook_id text NOT NULL, runbook_version integer NOT NULL, source_id uuid NOT NULL REFERENCES knowledge_sources(id),
 PRIMARY KEY(runbook_id,runbook_version,source_id),
 FOREIGN KEY(runbook_id,runbook_version) REFERENCES runbooks(id,version)
);
CREATE TABLE model_decisions (
 id uuid PRIMARY KEY, incident_id uuid NOT NULL REFERENCES incidents(id), provider text NOT NULL,
 requested_model text NOT NULL, actual_model text NOT NULL, provider_request_id text,
 policy_version text NOT NULL, evidence_digest text NOT NULL, candidates_digest text NOT NULL,
 normalized_result jsonb NOT NULL, usage jsonb, created_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE repair_operations (
 id uuid PRIMARY KEY, incident_id uuid NOT NULL REFERENCES incidents(id), node_id uuid NOT NULL REFERENCES nodes(id),
 decision_id uuid REFERENCES model_decisions(id), runbook_id text NOT NULL, runbook_version integer NOT NULL,
 status text NOT NULL CHECK(status IN ('proposed','staged','awaiting_approval','applying','verifying','succeeded','rolling_back','rolled_back','rejected','escalated')),
 base_config_hash text NOT NULL, plan_digest text NOT NULL, policy_version text NOT NULL,
 fencing_token bigint, lease_owner text, lease_until timestamptz,
 approved_by text, approved_digest text, approval_expires_at timestamptz,
 checkpoint_ref text, rollback_deadline timestamptz, created_at timestamptz NOT NULL DEFAULT now(), finished_at timestamptz,
 FOREIGN KEY(runbook_id,runbook_version) REFERENCES runbooks(id,version)
);
CREATE UNIQUE INDEX repair_one_mutation_per_node ON repair_operations(node_id)
 WHERE status IN ('applying','verifying','rolling_back');
CREATE TABLE availability_groups (
 code text PRIMARY KEY CHECK(code IN ('vpn','vpn_plus'))
);
INSERT INTO availability_groups(code) VALUES ('vpn'), ('vpn_plus');
CREATE TABLE node_availability_groups (
 node_id uuid NOT NULL REFERENCES nodes(id), group_code text NOT NULL REFERENCES availability_groups(code),
 PRIMARY KEY(node_id,group_code)
);
CREATE TABLE repair_group_leases (
 group_code text PRIMARY KEY REFERENCES availability_groups(code), operation_id uuid REFERENCES repair_operations(id),
 lease_owner text, lease_until timestamptz, blocked_reason text
);
CREATE TABLE audit_events (
 id uuid PRIMARY KEY, actor text NOT NULL, action text NOT NULL, object_type text NOT NULL, object_id text NOT NULL,
 occurred_at timestamptz NOT NULL DEFAULT now(), redacted_details jsonb NOT NULL, previous_hash text, event_hash text NOT NULL
);
-- Cross-table authorization, payment amount matching, grant serialization, refund totals,
-- per-tariff rollout locking, replay protection and monotonic fencing need application
-- transactions and integration tests. Local node journal/watchdog are separate components.
COMMIT;
