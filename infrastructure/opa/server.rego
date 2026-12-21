package system.authz

import rego.v1

default allow := false

allow if {
    input.method == "GET"
    input.path == ["health"]
}

allow if {
    input.method == "POST"
    input.path == ["v1", "data", "yogya", "authz", "decision"]
    token := opa.runtime().env.YOGYA_OPA_TOKEN
    is_string(token)
    count(token) == 64
    input.identity == token
}
