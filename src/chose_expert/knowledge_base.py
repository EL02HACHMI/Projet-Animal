from dataclasses import dataclass


@dataclass(frozen=True)
class Attribute:
    key: str
    label: str


@dataclass(frozen=True)
class Rule:
    rule_id: str
    conditions: dict[str, bool]
    conclusion: str


ATTRIBUTES = [
    Attribute("vivant", "Est-ce vivant ?"),
    Attribute("vole", "Est-ce que ca vole ?"),
    Attribute("plume", "Est-ce que ca a des plumes ?"),
    Attribute("marin", "Est-ce marin ?"),
    Attribute("pique", "Est-ce que ca pique ?"),
    Attribute("domestique", "Est-ce domestique ?"),
    Attribute("miaule", "Est-ce que ca miaule ?"),
    Attribute("trompe", "Est-ce que ca a une trompe ?"),
    Attribute("roule", "Est-ce que ca roule ?"),
    Attribute("jeu", "Est-ce un jeu ?"),
    Attribute("deux_roues", "Est-ce que ca a deux roues ?"),
    Attribute("roule_sur_route", "Est-ce que ca roule sur route ?"),
    Attribute("meuble", "Est-ce un meuble ?"),
    Attribute("pour_ranger", "Est-ce fait pour ranger ?"),
]


ATTRIBUTE_LABELS = {attribute.key: attribute.label for attribute in ATTRIBUTES}


RULES = [
    Rule(
        "R1",
        {"vivant": True, "vole": True, "plume": True, "marin": True},
        "mouette",
    ),
    Rule(
        "R2",
        {"vivant": True, "vole": True, "plume": True, "marin": False},
        "aigle",
    ),
    Rule(
        "R3",
        {"vivant": True, "vole": True, "plume": False, "pique": True},
        "moustique",
    ),
    Rule(
        "R4",
        {"vivant": True, "vole": True, "plume": False, "pique": False},
        "mouche",
    ),
    Rule(
        "R5",
        {"vivant": True, "vole": False, "domestique": True, "miaule": True},
        "chat",
    ),
    Rule(
        "R6",
        {"vivant": True, "vole": False, "domestique": True, "miaule": False},
        "chien",
    ),
    Rule(
        "R7",
        {"vivant": True, "vole": False, "domestique": False, "trompe": True},
        "elephant",
    ),
    Rule(
        "R8",
        {"vivant": True, "vole": False, "domestique": False, "trompe": False},
        "girafe",
    ),
    Rule(
        "R9",
        {"vivant": False, "roule": True, "jeu": True, "deux_roues": True},
        "trottinette",
    ),
    Rule(
        "R10",
        {"vivant": False, "roule": True, "jeu": True, "deux_roues": False},
        "ballon",
    ),
    Rule(
        "R11",
        {
            "vivant": False,
            "roule": True,
            "jeu": False,
            "roule_sur_route": True,
        },
        "voiture",
    ),
    Rule(
        "R12",
        {
            "vivant": False,
            "roule": True,
            "jeu": False,
            "roule_sur_route": False,
        },
        "train",
    ),
    Rule(
        "R13",
        {"vivant": False, "roule": False, "meuble": True, "pour_ranger": True},
        "armoire",
    ),
    Rule(
        "R14",
        {"vivant": False, "roule": False, "meuble": True, "pour_ranger": False},
        "chaise",
    ),
    Rule(
        "R15",
        {"vivant": False, "roule": False, "meuble": False},
        "verre",
    ),
]


RULES_BY_ID = {rule.rule_id: rule for rule in RULES}
RULES_BY_CONCLUSION = {rule.conclusion: rule for rule in RULES}
