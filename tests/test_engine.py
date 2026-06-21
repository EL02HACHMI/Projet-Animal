import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from chose_expert.engine import (
    backward_unknown_attributes,
    infer_backward,
    infer_chose,
    infer_mixed,
    mixed_unknown_attributes,
    useful_unknown_attributes,
)


def test_all_direct_rules_infer_expected_chose():
    examples = [
        ({"vivant": True, "vole": True, "plume": True, "marin": True}, "mouette"),
        ({"vivant": True, "vole": True, "plume": True, "marin": False}, "aigle"),
        ({"vivant": True, "vole": True, "plume": False, "pique": True}, "moustique"),
        ({"vivant": True, "vole": True, "plume": False, "pique": False}, "mouche"),
        ({"vivant": True, "vole": False, "domestique": True, "miaule": True}, "chat"),
        ({"vivant": True, "vole": False, "domestique": True, "miaule": False}, "chien"),
        ({"vivant": True, "vole": False, "domestique": False, "trompe": True}, "elephant"),
        ({"vivant": True, "vole": False, "domestique": False, "trompe": False}, "girafe"),
        ({"vivant": False, "roule": True, "jeu": True, "deux_roues": True}, "trottinette"),
        ({"vivant": False, "roule": True, "jeu": True, "deux_roues": False}, "ballon"),
        ({"vivant": False, "roule": True, "jeu": False, "roule_sur_route": True}, "voiture"),
        ({"vivant": False, "roule": True, "jeu": False, "roule_sur_route": False}, "train"),
        ({"vivant": False, "roule": False, "meuble": True, "pour_ranger": True}, "armoire"),
        ({"vivant": False, "roule": False, "meuble": True, "pour_ranger": False}, "chaise"),
        ({"vivant": False, "roule": False, "meuble": False}, "verre"),
    ]

    for facts, expected_chose in examples:
        result = infer_chose(facts)

        assert result.chose == expected_chose
        assert len(result.fired_rules) == 1


def test_partial_facts_do_not_trigger_final_conclusion():
    result = infer_chose({"vivant": True, "vole": True})

    assert result.chose is None
    assert result.fired_rules == []
    assert {rule.conclusion for rule in result.compatible_rules} == {
        "mouette",
        "aigle",
        "moustique",
        "mouche",
    }


def test_guided_question_order_follows_compatible_rules():
    assert useful_unknown_attributes({}) == ["vivant", "vole", "roule"]
    assert useful_unknown_attributes({"vivant": True}) == ["vole", "plume", "domestique"]
    assert useful_unknown_attributes({"vivant": True, "vole": True}) == [
        "plume",
        "marin",
        "pique",
    ]
    assert useful_unknown_attributes({"vivant": True, "vole": True, "plume": True}) == [
        "marin"
    ]
    assert useful_unknown_attributes({"vivant": False}) == ["roule", "jeu", "meuble"]


def test_backward_chaining_proves_or_rejects_hypothesis():
    proved = infer_backward(
        "chat",
        {"vivant": True, "vole": False, "domestique": True, "miaule": True},
    )
    rejected = infer_backward("chat", {"vivant": True, "vole": True})

    assert proved.chose == "chat"
    assert proved.fired_rules[0].rule_id == "R5"
    assert rejected.chose is None
    assert rejected.rejected_rule.rule_id == "R5"


def test_backward_questions_follow_selected_hypothesis():
    assert backward_unknown_attributes("chat", {}) == [
        "vivant",
        "vole",
        "domestique",
    ]
    assert backward_unknown_attributes("chat", {"vivant": True, "vole": False}) == [
        "domestique",
        "miaule",
    ]


def test_mixed_chaining_filters_then_tests_best_hypothesis():
    start = infer_mixed({})
    partial = infer_mixed({"vivant": True, "vole": False})

    assert start.target_rule is None
    assert mixed_unknown_attributes({}) == ["vivant", "vole", "roule"]
    assert partial.target_rule.conclusion == "chat"
    assert mixed_unknown_attributes({"vivant": True, "vole": False}) == [
        "domestique",
        "miaule",
    ]
