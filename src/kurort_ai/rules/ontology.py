"""П5: онтология противопоказаний (МКБ-10 x процедура). Демо-набор.

В проде — полная матрица из действующих перечней Минздрава; верифицируется врачом.
"""

KNOWN_PROCEDURES = frozenset(
    {
        "lfk", "balneotherapy", "electrophoresis", "mud_therapy", "massage",
        "kinesiotherapy", "aromatherapy", "hydrotherapy", "sauna", "dietotherapy",
        "halotherapy", "inhalation", "radon_baths", "hyperbaric_oxygenation",
    }
)
PROCEDURE_CONTRAINDICATIONS = {
    "mud_therapy": ("I10", "I11", "I12", "I13", "I15", "C"),
    "sauna": ("I10", "I11", "I20", "I25", "I50"),
    "radon_baths": ("C",),
    "electrophoresis": ("C",),
    "hyperbaric_oxygenation": ("J44",),
}
PREGNANCY_FORBIDDEN = ("mud_therapy", "sauna", "radon_baths", "electrophoresis")
HIGH_INTENSITY_MAX_AGE = 70
HIGH_INTENSITY_MAX_BMI = 35.0
ONTOLOGY_VERSION = "onto-2026.11-demo"
