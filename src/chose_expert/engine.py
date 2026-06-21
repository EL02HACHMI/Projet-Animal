from dataclasses import dataclass
from uuid import uuid4

from durable.engine import MessageNotHandledException
from durable.lang import m, post, ruleset, when_all

from .knowledge_base import ATTRIBUTES, RULES, RULES_BY_CONCLUSION, RULES_BY_ID, Rule


_ATTRIBUTE_KEYS = {attribute.key for attribute in ATTRIBUTES}
_QUESTION_PRIORITY = [
    "vivant",
    "vole",
    "roule",
    "plume",
    "domestique",
    "jeu",
    "meuble",
    "marin",
    "pique",
    "miaule",
    "trompe",
    "deux_roues",
    "roule_sur_route",
    "pour_ranger",
]
_DURABLE_RESULTS: dict[str, list[str]] = {}


@dataclass(frozen=True)
class InferenceResult:
    facts: dict[str, bool]
    chose: str | None
    fired_rules: list[Rule]
    compatible_rules: list[Rule]
    mode: str = "avant"
    target_rule: Rule | None = None
    rejected_rule: Rule | None = None


def _remember_result(context, rule_id: str) -> None:
    request_id = context.m.request_id
    _DURABLE_RESULTS.setdefault(request_id, []).append(rule_id)


with ruleset("chose_directe"):
    @when_all((m.vivant == True) & (m.vole == True) & (m.plume == True) & (m.marin == True))
    def r1(context):
        _remember_result(context, "R1")

    @when_all((m.vivant == True) & (m.vole == True) & (m.plume == True) & (m.marin == False))
    def r2(context):
        _remember_result(context, "R2")

    @when_all((m.vivant == True) & (m.vole == True) & (m.plume == False) & (m.pique == True))
    def r3(context):
        _remember_result(context, "R3")

    @when_all((m.vivant == True) & (m.vole == True) & (m.plume == False) & (m.pique == False))
    def r4(context):
        _remember_result(context, "R4")

    @when_all((m.vivant == True) & (m.vole == False) & (m.domestique == True) & (m.miaule == True))
    def r5(context):
        _remember_result(context, "R5")

    @when_all((m.vivant == True) & (m.vole == False) & (m.domestique == True) & (m.miaule == False))
    def r6(context):
        _remember_result(context, "R6")

    @when_all((m.vivant == True) & (m.vole == False) & (m.domestique == False) & (m.trompe == True))
    def r7(context):
        _remember_result(context, "R7")

    @when_all((m.vivant == True) & (m.vole == False) & (m.domestique == False) & (m.trompe == False))
    def r8(context):
        _remember_result(context, "R8")

    @when_all((m.vivant == False) & (m.roule == True) & (m.jeu == True) & (m.deux_roues == True))
    def r9(context):
        _remember_result(context, "R9")

    @when_all((m.vivant == False) & (m.roule == True) & (m.jeu == True) & (m.deux_roues == False))
    def r10(context):
        _remember_result(context, "R10")

    @when_all((m.vivant == False) & (m.roule == True) & (m.jeu == False) & (m.roule_sur_route == True))
    def r11(context):
        _remember_result(context, "R11")

    @when_all((m.vivant == False) & (m.roule == True) & (m.jeu == False) & (m.roule_sur_route == False))
    def r12(context):
        _remember_result(context, "R12")

    @when_all((m.vivant == False) & (m.roule == False) & (m.meuble == True) & (m.pour_ranger == True))
    def r13(context):
        _remember_result(context, "R13")

    @when_all((m.vivant == False) & (m.roule == False) & (m.meuble == True) & (m.pour_ranger == False))
    def r14(context):
        _remember_result(context, "R14")

    @when_all((m.vivant == False) & (m.roule == False) & (m.meuble == False))
    def r15(context):
        _remember_result(context, "R15")


def infer_chose(raw_facts: dict[str, bool | None]) -> InferenceResult:
    facts = _clean_facts(raw_facts)
    compatible_rules = _find_compatible_rules(facts)
    fired_rule_ids = _run_durable_rules(facts)
    fired_rules = [RULES_BY_ID[rule_id] for rule_id in fired_rule_ids]
    chose = fired_rules[0].conclusion if fired_rules else None

    return InferenceResult(
        facts=facts,
        chose=chose,
        fired_rules=fired_rules,
        compatible_rules=compatible_rules,
        mode="avant",
    )


def infer_backward(goal: str, raw_facts: dict[str, bool | None]) -> InferenceResult:
    facts = _clean_facts(raw_facts)
    target_rule = RULES_BY_CONCLUSION[goal]

    if _rule_has_conflict(target_rule, facts):
        return InferenceResult(
            facts=facts,
            chose=None,
            fired_rules=[],
            compatible_rules=[],
            mode="arriere",
            target_rule=target_rule,
            rejected_rule=target_rule,
        )

    if not missing_conditions(target_rule, facts):
        return InferenceResult(
            facts=facts,
            chose=target_rule.conclusion,
            fired_rules=[target_rule],
            compatible_rules=[target_rule],
            mode="arriere",
            target_rule=target_rule,
        )

    return InferenceResult(
        facts=facts,
        chose=None,
        fired_rules=[],
        compatible_rules=[target_rule],
        mode="arriere",
        target_rule=target_rule,
    )


def infer_mixed(raw_facts: dict[str, bool | None]) -> InferenceResult:
    facts = _clean_facts(raw_facts)
    forward_result = infer_chose(facts)
    if forward_result.chose:
        return InferenceResult(
            facts=forward_result.facts,
            chose=forward_result.chose,
            fired_rules=forward_result.fired_rules,
            compatible_rules=forward_result.compatible_rules,
            mode="mixte",
            target_rule=forward_result.fired_rules[0],
        )

    compatible_rules = _find_compatible_rules(facts)
    target_rule = _best_mixed_target(compatible_rules, facts) if facts else None
    return InferenceResult(
        facts=facts,
        chose=None,
        fired_rules=[],
        compatible_rules=compatible_rules,
        mode="mixte",
        target_rule=target_rule,
    )


def missing_conditions(rule: Rule, facts: dict[str, bool]) -> dict[str, bool]:
    return {
        key: expected_value
        for key, expected_value in rule.conditions.items()
        if key not in facts
    }


def useful_unknown_attributes(
    raw_facts: dict[str, bool | None], limit: int = 3
) -> list[str]:
    facts = _clean_facts(raw_facts)
    useful_keys = set()

    for rule in _find_compatible_rules(facts):
        useful_keys.update(missing_conditions(rule, facts))

    return [key for key in _QUESTION_PRIORITY if key in useful_keys][:limit]


def backward_unknown_attributes(
    goal: str, raw_facts: dict[str, bool | None], limit: int = 3
) -> list[str]:
    facts = _clean_facts(raw_facts)
    rule = RULES_BY_CONCLUSION[goal]
    if _rule_has_conflict(rule, facts):
        return []

    missing_keys = set(missing_conditions(rule, facts))
    return [key for key in _QUESTION_PRIORITY if key in missing_keys][:limit]


def mixed_unknown_attributes(
    raw_facts: dict[str, bool | None], limit: int = 3
) -> list[str]:
    result = infer_mixed(raw_facts)
    if not result.facts:
        return useful_unknown_attributes(raw_facts, limit=limit)
    if not result.target_rule or result.chose:
        return []

    missing_keys = set(missing_conditions(result.target_rule, result.facts))
    return [key for key in _QUESTION_PRIORITY if key in missing_keys][:limit]


def _clean_facts(raw_facts: dict[str, bool | None]) -> dict[str, bool]:
    return {
        key: value
        for key, value in raw_facts.items()
        if key in _ATTRIBUTE_KEYS and isinstance(value, bool)
    }


def _find_compatible_rules(facts: dict[str, bool]) -> list[Rule]:
    compatible_rules = []
    for rule in RULES:
        if not _rule_has_conflict(rule, facts):
            compatible_rules.append(rule)
    return compatible_rules


def _rule_has_conflict(rule: Rule, facts: dict[str, bool]) -> bool:
    return any(
        facts.get(key) is not None and facts[key] != expected_value
        for key, expected_value in rule.conditions.items()
    )


def _best_mixed_target(rules: list[Rule], facts: dict[str, bool]) -> Rule | None:
    if not rules:
        return None

    return min(
        rules,
        key=lambda rule: (len(missing_conditions(rule, facts)), RULES.index(rule)),
    )


def _run_durable_rules(facts: dict[str, bool]) -> list[str]:
    request_id = str(uuid4())
    _DURABLE_RESULTS[request_id] = []
    payload = {"sid": request_id, "request_id": request_id, **facts}

    try:
        post("chose_directe", payload)
    except MessageNotHandledException:
        pass

    return _DURABLE_RESULTS.pop(request_id, [])
