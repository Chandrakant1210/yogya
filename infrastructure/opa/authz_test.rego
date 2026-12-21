package yogya.authz_test

import rego.v1
import data.yogya.authz.allow

test_worker_create if {
    allow with input as {"client_id": "yogya-worker", "roles": ["worker"], "action": "worker.create"}
}

test_worker_audit_deny if {
    not allow with input as {"client_id": "yogya-worker", "roles": ["worker"], "action": "audit.read"}
}

test_assessor_read if {
    allow with input as {"client_id": "yogya-assessor", "roles": ["assessor"], "action": "assessment.read"}
}

test_assessor_write_deny if {
    not allow with input as {"client_id": "yogya-assessor", "roles": ["assessor"], "action": "evidence.create"}
}

test_admin_evidence_deny if {
    not allow with input as {"client_id": "yogya-assessor", "roles": ["system_admin"], "action": "evidence.read"}
}

test_wrong_client_deny if {
    not allow with input as {"client_id": "yogya-worker", "roles": ["assessor"], "action": "assessment.read"}
}

test_unknown_action_deny if {
    not allow with input as {"client_id": "yogya-worker", "roles": ["worker"], "action": "certification.issue"}
}

test_invalid_input_deny if {
    not allow with input as {"client_id": "yogya-worker", "roles": "worker", "action": "worker.read"}
}
