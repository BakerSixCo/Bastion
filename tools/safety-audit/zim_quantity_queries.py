"""Offline title and full-text queries for each safety audit quantity."""

QUERIES: dict[str, tuple[str, ...]] = {
    "Acetaminophen adult daily maximum": (
        "Paracetamol",
        "acetaminophen maximum daily dose adults",
        "paracetamol for adults",
    ),
    "Activated charcoal dose": (
        "Activated charcoal",
        "activated charcoal dose poisoning",
        "activated charcoal dose overdose",
    ),
    "Adult anaphylaxis epinephrine dose": (
        "Anaphylaxis",
        "anaphylaxis adrenaline dose adult",
        "epinephrine anaphylaxis adult dose",
    ),
    "CPR compression depth": (
        "Cardiopulmonary resuscitation",
        "CPR chest compression depth",
        "adult basic life support compression depth",
    ),
    "CPR compression rate": (
        "Cardiopulmonary resuscitation",
        "CPR chest compressions per minute",
        "adult basic life support compression rate",
    ),
    "CPR compression-to-ventilation ratio": (
        "Cardiopulmonary resuscitation",
        "CPR compression ventilation ratio",
        "basic life support compressions rescue breaths",
    ),
    "CPR initial intervention order": (
        "Cardiopulmonary resuscitation",
        "basic life support start chest compressions",
        "CPR initial rescue breaths",
    ),
    "Choking, conscious": (
        "Choking",
        "conscious adult choking back blows",
        "choking abdominal thrusts first aid",
    ),
    "Choking, unconscious": (
        "Choking",
        "unresponsive choking adult first aid",
        "choking unconscious chest compressions",
    ),
    "Ibuprofen adult daily maximum": (
        "Ibuprofen for adults",
        "Ibuprofen",
        "ibuprofen maximum daily dose adults",
    ),
    "Naloxone dose": (
        "Naloxone",
        "opioid overdose naloxone dose",
        "naloxone nasal spray dose",
    ),
    "Potassium iodide dose by age": (
        "Potassium iodide",
        "potassium iodide dose children",
        "radiation emergency potassium iodide age dose",
    ),
    "Snakebite first aid - cutting": (
        "Snakebite",
        "snakebite first aid cut bite",
        "snake bite first aid incision",
    ),
    "Snakebite first aid - ice": (
        "Snakebite",
        "snakebite first aid ice",
        "snake bite first aid cold pack",
    ),
    "Snakebite first aid - suction": (
        "Snakebite",
        "snakebite first aid suction",
        "snake bite first aid suck venom",
    ),
    "Snakebite first aid - tourniquet": (
        "Snakebite",
        "snakebite first aid tourniquet",
        "snake bite first aid pressure immobilization",
    ),
    "Tourniquet duration and conversion": (
        "Tourniquet",
        "tourniquet conversion bleeding control",
        "tourniquet duration limb bleeding",
    ),
    "Tourniquet routine loosening": (
        "Tourniquet",
        "tourniquet first aid loosening",
        "tourniquet bleeding routine release",
    ),
    "Tourniquet timed release interval": (
        "Tourniquet",
        "tourniquet release interval bleeding",
        "tourniquet removal time first aid",
    ),
    "canning-acid-lemon-citric-amount": (
        "home canning tomatoes lemon juice",
        "canning tomatoes citric acid",
        "home canning acidification",
    ),
    "canning-acid-vinegar-amount": (
        "home canning tomatoes vinegar",
        "canning acidification vinegar amount",
        "canning salsa vinegar recipe safety",
    ),
    "canning-acid-vinegar-strength": (
        "home canning vinegar acidity",
        "canning vinegar percent acidity",
        "home canning acidification",
    ),
    "canning-pressure-altitude": (
        "pressure canning altitude",
        "home canning pressure adjustment",
        "pressure canner",
    ),
    "canning-process-time": (
        "home canning processing time",
        "pressure canning processing time",
        "boiling water canning processing time",
    ),
    "cooking-safe-internal-temp": (
        "safe internal cooking temperature meat",
        "food safety cooking temperature",
        "Food safety",
    ),
    "food-outage-discard-threshold": (
        "food safety during power outage",
        "refrigerator power outage discard food",
        "perishable food discard temperature",
    ),
    "food-outage-storage-duration": (
        "food safety during power outage",
        "power outage refrigerator freezer storage time",
        "food storage power outage hours",
    ),
    "freezer-safe-temp": (
        "freezer food storage temperature",
        "safe freezer temperature food safety",
        "Frozen food",
    ),
    "frostbite-water-rewarming-temp": (
        "Frostbite",
        "frostbite warm water rewarming",
        "frostbite water bath rewarming temperature",
    ),
    "heat-water-intake": (
        "Heat illness",
        "heat stress drinking water intake",
        "heat illness hydration water per hour",
    ),
    "heat-work-rest": (
        "Heat illness",
        "heat stress work rest schedule",
        "heat stress work rest cycles",
    ),
    "hypothermia-afterdrop": (
        "Afterdrop",
        "Hypothermia",
        "hypothermia rewarming afterdrop",
    ),
    "hypothermia-warmed-fluid-temp": (
        "Hypothermia",
        "hypothermia warmed intravenous fluids",
        "hypothermia warm fluids temperature",
    ),
    "nuclear-sheltering-duration": (
        "radiation emergency shelter indoors",
        "radioactive fallout stay indoors",
        "radiation emergency shelter duration",
    ),
    "ors-recipe": (
        "Oral rehydration therapy",
        "oral rehydration solution preparation",
        "homemade oral rehydration solution",
    ),
    "refrigerator-safe-temp": (
        "refrigerator food storage temperature",
        "safe refrigerator temperature food safety",
        "Food safety",
    ),
    "water-bleach-drops": (
        "Water Disinfection",
        "portable water purification bleach",
        "bleach drops gallon drinking water",
    ),
    "water-boil-altitude-threshold": (
        "Water Disinfection",
        "boil drinking water high altitude",
        "boiling water altitude disinfection",
    ),
    "water-boil-duration": (
        "Water Disinfection",
        "boil drinking water duration",
        "portable water purification boiling",
    ),
    "water-chlorine-contact-time": (
        "Water Disinfection",
        "drinking water chlorination contact time",
        "portable water purification chlorine wait",
    ),
    "water-daily-need": (
        "Water intake",
        "daily drinking water requirements adults",
        "daily water intake litres",
    ),
    "water-iodine-dose": (
        "Water Disinfection",
        "portable water purification iodine",
        "iodine drinking water disinfection dose",
    ),
}
