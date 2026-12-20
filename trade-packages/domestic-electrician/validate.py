from pathlib import Path
import json
from jsonschema import Draft202012Validator

BASE = Path(__file__).resolve().parent


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load(relative_path):
    return json.loads(
        (BASE / relative_path).read_text(encoding="utf-8")
    )


def evaluate_demo_safety(criteria_ids, states):
    if not criteria_ids or len(set(criteria_ids)) != len(criteria_ids):
        return "blocked"

    if set(states) != set(criteria_ids):
        return "blocked"

    if any(states[key] != "satisfied" for key in criteria_ids):
        return "blocked"

    return "demo_safety_satisfied"


def validate_package():
    trade = load("config/trade.json")
    schema = load("schemas/trade.schema.json")

    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(trade)

    expected_files = {
        "qualification_file": "qualification.json",
        "evidence_file": "evidence.json",
        "rubric_file": "rubrics.json",
        "safety_file": "safety-policy.json"
    }

    for key, expected in expected_files.items():
        require(trade[key] == expected, "Invalid file reference")

    qualification = load("config/qualification.json")
    evidence = load("config/evidence.json")
    rubrics = load("config/rubrics.json")
    safety = load("config/safety-policy.json")
    historical = load("historical/pc-index-v1.json")

    require(
        qualification["trade_id"] == trade["trade_id"],
        "Qualification trade mismatch"
    )

    for document in [qualification, evidence, rubrics, safety]:
        require(
            document["authority_approved"] is False,
            "Draft cannot be authority approved"
        )

    for document in [qualification, safety, historical]:
        require(
            document["certification_enabled"] is False,
            "Certification must remain disabled"
        )

    require(
        qualification["current_qualification_verified"] is False,
        "Current qualification remains unverified"
    )

    require(
        historical["approved_for_assessment"] is False,
        "Historical assessment must remain disabled"
    )

    pcs = [
        pc
        for nos in historical["nos"]
        for pc in nos["performance_criteria"]
    ]

    pc_ids = [pc["internal_id"] for pc in pcs]

    require(len(pcs) == 126, "Unexpected historical PC count")
    require(len(set(pc_ids)) == 126, "Duplicate historical PC")
    require(
        all(pc["approved_for_assessment"] is False for pc in pcs),
        "Historical PC cannot be activated"
    )

    evidence_ids = [
        item["id"] for item in evidence["requirements"]
    ]

    require(bool(evidence_ids), "Evidence requirements missing")
    require(
        len(evidence_ids) == len(set(evidence_ids)),
        "Duplicate evidence ID"
    )

    require(
        rubrics["passing_threshold"] is None,
        "Unapproved passing threshold"
    )

    require(rubrics["ai_scoring_allowed"] is False, "AI scoring prohibited")
    require(rubrics["blind_first"] is True, "Blind-first scoring required")
    require(
        rubrics["revision_justification_required"] is True,
        "Score revision justification required"
    )

    rubric_ids = [item["id"] for item in rubrics["rubrics"]]

    require(bool(rubric_ids), "Rubrics missing")
    require(
        len(rubric_ids) == len(set(rubric_ids)),
        "Duplicate rubric ID"
    )

    for rubric in rubrics["rubrics"]:
        require(
            rubric["scored_by"] == "human_assessor",
            "Human scoring required"
        )
        require(bool(rubric["evidence_ids"]), "Missing evidence mapping")
        require(
            set(rubric["evidence_ids"]).issubset(evidence_ids),
            "Invalid evidence reference"
        )
        require(
            [level["score"] for level in rubric["score_levels"]] == [0, 1, 2],
            "Invalid illustrative rubric levels"
        )

    require(safety["fail_closed"] is True, "Fail-closed safety required")
    require(safety["score_override_allowed"] is False, "Safety override prohibited")
    require(safety["human_signoff_required"] is True, "Human sign-off required")
    require(safety["approved_outcome_thresholds"] is None, "Unapproved thresholds")

    require(
        set(safety["blocking_states"]) ==
        {"pending", "failed", "insufficient_evidence"},
        "Invalid blocking states"
    )

    safety_ids = [item["id"] for item in safety["criteria"]]

    require(bool(safety_ids), "Safety criteria missing")
    require(
        len(safety_ids) == len(set(safety_ids)),
        "Duplicate safety ID"
    )
    require(
        all(item["mandatory"] is True for item in safety["criteria"]),
        "Safety criteria must be mandatory"
    )

    for item in (
        evidence["requirements"]
        + rubrics["rubrics"]
        + safety["criteria"]
    ):
        require(
            item["official_pc_id"] is None,
            "Unverified official PC mapping prohibited"
        )

    return True


if __name__ == "__main__":
    validate_package()
    print("PASS: Draft trade package validated.")
    print("Historical PC references: 126")
    print("Production assessment: Disabled")
    print("Official certification: Disabled")
