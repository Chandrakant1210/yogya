package yogya.authz

import rego.v1

policy_version := "0.1.0"

all_roles := {"worker", "assessor", "senior_assessor", "trade_admin", "auditor", "system_admin"}
review_roles := {"assessor", "senior_assessor", "auditor"}

client_roles := {
    "yogya-worker": {"worker"},
    "yogya-assessor": all_roles - {"worker"},
}

permissions := {
    "identity.read": all_roles,
    "trade.read": all_roles,
    "worker.create": {"worker"},
    "worker.read": {"worker"},
    "assessment.create": {"worker"},
    "assessment.read": review_roles | {"worker"},
    "evidence.create": {"worker"},
    "evidence.read": review_roles | {"worker"},
    "audit.read": review_roles,
}

default allow := false

allow if {
    is_array(input.roles)
    some role in input.roles
    role in client_roles[input.client_id]
    role in permissions[input.action]
}

decision := {"allow": allow, "policy_version": policy_version}
