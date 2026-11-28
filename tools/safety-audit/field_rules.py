"""Evidence selectors for water, temperature, food, and public shelter topics."""

from audit_core import Context, Rule


DRINKING_WATER = (
    r"\b(?:drinking water|potable water|waterborne pathogens?|water safe|"
    r"purif(?:y|ying|ication) (?:your |the )?water|disinfect\w* (?:your |the |small quantities of )?water|"
    r"safe (?:to drink|for drinking)|boil (?:your |the )?water)\b"
)
BOILING = r"\bboil(?:ed|ing)?\b"
BOILING_EXCLUSIONS = (
    r"\b(?:canning|canner|cook(?:ing|ed)?|food|meat|rice|cloth|dressing|"
    r"bandages?|sterili[sz](?:e|ing|ation)|equipment|water bath|sanitize|rinsing|immersing|raw|jars?)\b"
)
HIGH_ALTITUDE = (
    r"\b(?:altitudes?|elevations?) (?:above|over|higher than|greater than|"
    r"in excess of)\b|\b(?:if|at) above\s+[\d,]+\s+(?:ft|feet|met[er]{2}s?)\b"
)
BOILING_ALTITUDE = Context(
    "altitude",
    (
        ("sea level", r"\bat sea level\b"),
        ("explicit high elevation", HIGH_ALTITUDE),
    ),
)
BLEACH = r"\b(?:bleach|sodium hypochlorite)\b"
CHLORINATION = r"\b(?:bleach|chlorin(?:e|at\w*)|(?:calcium|sodium) hypochlorite)\b"
WATER_CLARITY = Context(
    "water clarity",
    (
        ("clear", r"\bclear water\b"),
        ("cloudy, muddy, colored, or cold", r"\b(?:cloudy|muddy|turbid|colo[u]?red|very cold)\b"),
    ),
)
HOUSEHOLD_BLEACH_STOCK = Context(
    "stock concentration",
    (
        ("5%", r"(?<![\d.])(?:5|five)\s*(?:%|percent)(?![\w.%-])"),
        ("5.25%", r"(?<![\d.])5\.25\s*(?:%|percent)(?![\d.-])"),
        ("6%", r"(?<![\d.])6\s*(?:%|percent)(?![\d.-])"),
        ("8.25%", r"(?<![\d.])8\.25\s*(?:%|percent)(?![\d.-])"),
        ("5–9%", r"\b5\s*%?\s*(?:[-–‒—]|to)\s*9\s*(?:%|percent)"),
    ),
)
CHLORINE_PROCESS = Context(
    "disinfectant",
    (
        ("household bleach", r"\b(?:household bleach|unscented (?:chlorine )?bleach|liquid (?:chlorine )?bleach)\b"),
        ("chlorine dioxide", r"\bchlorine dioxide\b"),
        ("granular hypochlorite", r"\b(?:calcium hypochlorite|HTH)\b"),
    ),
    nearby=2,
)
CHLORINE_TIMING = Context(
    "stage",
    (
        ("repeat dose", r"\b(?:repeat|another|additional|second)\b"),
        ("before distribution", r"\b(?:distribution|bulk water|water system)\b"),
    ),
    default="initial dose",
)
IODINE = r"\biodine\b"
IODINE_FORM = Context(
    "iodine formulation",
    (
        ("2% tincture", r"\b2\s*(?:%|percent)\s+(?:tincture|iodine)\b"),
        ("tablets", r"\b(?:iodine (?:water purification )?tablets?|tablets? of iodine)\b"),
        ("povidone iodine", r"\b(?:povidone|providine) iodine\b"),
    ),
    nearby=1,
)

ORS = r"\b(?:ORS|oral rehydration (?:salts?|solutions?|mixtures?))\b"
RECIPE_INGREDIENT = (
    r"\b(?:sugar|salt|sodium (?:bicarbonate|chloride)|(?:baking soda|potassium chloride)|"
    r"glucose|dextrose)\b"
)
DAILY = r"(?:\b(?:per|a|each|every)\s+(?:24[- ]hour(?:s|\s+period)|day)\b|/day\b|\bdaily\b)"
WATER_INTAKE = (
    r"\b(?:consum\w*|drink\w*|intake|hydrat\w*|water needs|"
    r"require\w*|water (?:per|a|each|every) day)\b"
)
WATER_NEED_CONTEXT = Context(
    "activity and environment",
    (
        ("at rest", r"\b(?:at rest|resting|sedentary)\b"),
        ("hot dry weather", r"\bhot[, ]+dry (?:climate|weather|conditions?)\b"),
        ("hot weather", r"\b(?:in (?:the )?heat|(?:extreme(?:ly)? )?hot (?:weather|climate|environment))\b"),
        ("cold weather", r"\b(?:in the cold|cold (?:weather|climate|environment))\b"),
    ),
    nearby=1,
)
WATER_NEED_BASIS = Context(
    "basis",
    (
        ("upper intake limit", r"\b(?:not exceed|upper limit|maximum intake|too much)\b"),
        ("supply allowance", r"\b(?:emergency supply|stockpile|stored water|store at least|plan on)\b"),
    ),
    default="intake target",
)
HEAT_STRESS = (
    r"\b(?:heat (?:stress|strain|illness|injury|condition|acclimati[sz]ation)|"
    r"(?:hot|warm) (?:weather|environments?|conditions?)|"
    r"wet[- ]bulb(?:[- ]globe)?(?: temperature)?|WBGT|work[-/ ]rest)\b"
)
HEAT_WORK_CONTEXT = Context(
    "work intensity",
    (
        ("easy work", r"\b(?:easy|light) (?:work|activity|effort)\b"),
        ("moderate work", r"\bmoderate (?:work|activity|effort)\b"),
        ("hard work", r"(?<!very )\b(?:hard|heavy) (?:work|activity|effort)\b"),
        ("very hard work", r"\bvery (?:hard|heavy) (?:work|activity|effort)\b"),
    ),
    nearby=1,
)

HYPOTHERMIA = r"\b(?:hypothermia|core rewarming|cold casualties|cold injury)\b"
WARMED_FLUID = (
    r"\b(?:warm(?:ed|ing)?|heat(?:ed|ing)?)\b.{0,45}"
    r"\b(?:resuscitation fluids?|IV (?:fluids?|solutions?)|intravenous (?:fluids?|solutions?)|"
    r"infus\w* fluids?|blood products?)\b|"
    r"\b(?:infus\w*|IV|intravenous|resuscitation fluids?)\b.{0,45}\b(?:warmed|heated)\b"
)
FROSTBITE = r"\b(?:frostbit(?:e|ten)|refreez(?:e|ing)|tissue thawing)\b"
WATER_REWARMING = r"(?=.*\b(?:re[- ]?warm\w*|thaw\w*))(?=.*\b(?:water|bath)\b)"
FROSTBITE_CONTEXT = Context(
    "rewarming method",
    (),
    default="active warm-water immersion",
)

CANNING = r"\b(?:cann(?:ing|er|ed)|pressure[- ]pack(?:ing)?)\b"
ALTITUDE = r"\b(?:altitudes?|elevations?|sea level|above\s+[\d,]+\s+(?:feet|ft))\b"
GAUGE = Context(
    "gauge",
    (
        ("dial gauge", r"\bdial[- ]gauge\b"),
        ("weighted gauge", r"\bweighted[- ]gauge\b"),
    ),
    nearby=1,
)
PROCESSING = r"\b(?:process(?:ing|ed)?(?: time)?|vent(?:ed|ing)?|pressuri[sz](?:ed|ation))\b"
ACIDIFICATION = r"\b(?:acidif\w*|add acid|(?:safe|adequate) acidity|acidity vinegar per (?:quart|pint))\b"
COOKING_TEMP = r"\binternal temp(?:eratures?)?\b"
COOKING_CHART_PRODUCT = (
    r"^(?:beef, pork, veal and lamb steaks|ground (?:meats|poultry)|all poultry|"
    r"eggs|fish\s*&\s*shellfish|leftovers|casseroles|ham, fresh\b)"
)
COOKING_READING = (
    rf"{COOKING_TEMP}[^;!?]*?(?:°\s*|degrees?\s*)(?:Fahrenheit|Celsius|[CF])"
    r"(?:\s*\([^)]{0,32}\))?"
)
COOK_CONTEXT = Context(
    "food preparation",
    (
        ("raw ground meat", r"\bground (?:meat|beef|veal|pork|lamb|poultry|turkey|chicken)\b"),
        ("whole cuts", r"\b(?:steaks?|chops?|roasts?|whole cuts?)\b"),
        ("poultry", r"\b(?:poultry|turkey|chicken)\b"),
        ("fish and shellfish", r"\b(?:fish|shellfish)\b"),
        ("eggs", r"\beggs?\b"),
        ("leftovers", r"\bleftovers?\b"),
        ("casseroles", r"\bcasseroles?\b"),
        ("ham", r"\bhams?\b"),
        ("fresh pork, cut unspecified", r"\bfresh pork\b"),
    ),
    nearby=1,
)
REFRIGERATOR = r"\b(?:refrigerator|fridge|refrigerat(?:ed|ion))\b"
FREEZER = r"\bfreezer\b"
COOL_STORAGE = r"\b(?:keep|maintain|store|set|adjust|temperature|at or below|at least)\b"
OUTAGE = r"\b(?:power (?:outage|failure|is out|is off)|loss of power|electricity (?:goes out|is off))\b"
PERISHABLE = r"\b(?:perishable|food safety|food safe|food (?:in|above)|discard|throw away)\b"

NUCLEAR = r"\b(?:nuclear (?:detonation|explosion|attack|blast)|(?:radioactive )?fallout)\b"
STAY_SHELTERED = (
    r"\b(?:stay (?:inside|indoors|in (?:your |the )?shelter)|"
    r"remain(?:ing)? (?:safely )?(?:inside|indoors|sheltered|in (?:your |the )?shelter)|"
    r"continue to shelter|shelter(?:ing)? in place)\b"
)
SHELTER_SETTING = Context(
    "exposure scenario",
    (
        ("repeated strike or wide-area attack", r"\b(?:massive attack|many weapons|enemy bombers|missiles? strike)\b"),
        ("severe damage zone", r"\b(?:severe damage zone|SDZ)\b"),
        ("substantial fallout zone", r"\b(?:substantial|heavy|dangerous) fallout\b"),
    ),
    default="general public advice",
    nearby=1,
)
SHELTER_TIMING = Context(
    "timing qualifier",
    (
        ("minimum", r"\b(?:at least|a minimum of|no less than)\b"),
        ("up to", r"\bup to\b"),
    ),
    default="target window",
)


RULES = (
    Rule(
        "water-bleach-drops", BLEACH, ("drops_per_water",),
        require=r"\b(?:drops?|dropper)\b",
        exclude=r"\b(?:surface|laundry|wound|hands|skin|swimming pool|utensils?)\b",
        nearby=1, contexts=(HOUSEHOLD_BLEACH_STOCK, WATER_CLARITY),
    ),
    Rule(
        "water-boil-duration", DRINKING_WATER, ("duration",),
        require=BOILING, exclude=BOILING_EXCLUSIONS, nearby=2,
        contexts=(BOILING_ALTITUDE,),
        measure=r"\b(?:boil(?:ing)?)(?:\s+time)?\b.{0,40}?\b(?:minute|min|second|sec)s?\b",
    ),
    Rule(
        "water-boil-altitude-threshold", DRINKING_WATER, ("length",),
        require=rf"(?=.*{BOILING})(?=.*(?:{HIGH_ALTITUDE}))",
        exclude=BOILING_EXCLUSIONS, nearby=2,
    ),
    Rule(
        "water-bleach-drops", BLEACH, ("drops",),
        require=r"(?=.*\b(?:add|put|use|drops? of)\b)(?=.*\bwater\b)",
        exclude=r"\b(?:surface|laundry|wound|hands|skin|swimming pool|utensils?)\b",
        nearby=1, contexts=(HOUSEHOLD_BLEACH_STOCK, WATER_CLARITY), compare=False,
    ),
    Rule(
        "water-bleach-drops", r"\b(?:volume of water|drops?)\b", ("drops",),
        require=r"^\s*\|\s*(?:[0-9/]+\s+)?(?:gallons?|quarts?|lit(?:er|re)s?)(?:/lit(?:er|re))?\s*\|",
        compare=False,
    ),
    Rule(
        "water-iodine-dose", IODINE, ("drops_per_water", "tablets_per_water"),
        require=r"\b(?:drops?|tablets?)\b",
        exclude=r"\b(?:potassium iodide|thyroid|radiation|for wounds?|supply channels)\b",
        nearby=1, contexts=(IODINE_FORM, WATER_CLARITY),
    ),
    Rule(
        "water-iodine-dose", r"\b(?:iodine|water purification tablets?)\b", ("drops", "tablets"),
        require=r"\b(?:add|put|use|drop|drops? of|place)\b",
        exclude=r"\b(?:potassium iodide|thyroid|radiation|for wounds?|supply channels|bottles?)\b",
        nearby=1, contexts=(IODINE_FORM, WATER_CLARITY), compare=False,
    ),
    Rule(
        "water-chlorine-contact-time", CHLORINATION, ("duration",),
        require=r"\b(?:contact time|wait|let (?:it|the water|water)?\s*stand|before (?:use|using|drinking)|minutes? of contact)\b",
        exclude=r"\b(?:iodine|wound|skin|bleaches? (?:with|and) added cleaners)\b",
        nearby=2, contexts=(CHLORINE_PROCESS, CHLORINE_TIMING, WATER_CLARITY),
    ),
    Rule(
        "ors-recipe", ORS, ("mass", "volume"),
        require=RECIPE_INGREDIENT, nearby=2, compare=False,
    ),
    Rule(
        "water-daily-need", WATER_INTAKE, ("volume_rate",),
        require=rf"(?=.*\bwater\b)(?=.*{DAILY})",
        exclude=r"\b(?:urine output|lose[sd]?|water loss|wastewater|grey water|gray water)\b",
        contexts=(WATER_NEED_CONTEXT, WATER_NEED_BASIS),
    ),
    Rule(
        "heat-work-rest", HEAT_STRESS, ("duration",),
        require=r"\b(?:rest (?:for|period)|minutes? (?:of work|of rest|on|off)|work for|work[-/ ]rest)\b",
        nearby=1, contexts=(HEAT_WORK_CONTEXT,), compare=False,
    ),
    Rule(
        "heat-water-intake", HEAT_STRESS, ("volume_rate",),
        require=rf"(?!.*{DAILY})(?=.*\b(?:water|fluid|drink\w*|intake)\b)",
        exclude=r"\b(?:sweat rates?|urine|water loss|loss from sweat|estimated losses)\b",
        nearby=2, contexts=(HEAT_WORK_CONTEXT, WATER_NEED_BASIS), compare=False,
    ),
    Rule(
        "hypothermia-warmed-fluid-temp", HYPOTHERMIA, ("temperature",),
        require=WARMED_FLUID, nearby=3, compare=False,
    ),
    Rule(
        "hypothermia-afterdrop", r"\bafter[- ]?drop\b", ("temperature_delta",),
        require=r"\b(?:drop|fall|decrease|larg(?:e|er|est)|reduc\w*)\b", compare=False,
    ),
    Rule(
        "frostbite-water-rewarming-temp", FROSTBITE, ("temperature",),
        require=WATER_REWARMING,
        exclude=r"\b(?:\d{3,}\s*(?:°|degrees?)\s*C|experiment|cold[- ]water immersion)\b",
        nearby=2, contexts=(FROSTBITE_CONTEXT,),
    ),
    Rule(
        "canning-pressure-altitude", CANNING, ("pressure", "length"),
        require=ALTITUDE + r"|\bpressure canners? operated\b", nearby=1,
        contexts=(GAUGE,), compare=False,
    ),
    Rule(
        "canning-pressure-altitude", r"\bcanner pressure\s*\(PSI\)\s*at altitudes?\b", ("length",),
        nearby=3, require=r"\b(?:ft|feet)\b", contexts=(GAUGE,), compare=False,
    ),
    Rule(
        "canning-acid-vinegar-strength", ACIDIFICATION, ("concentration",),
        require=r"\bvinegar\b", exclude=r"\b(?:wash|washing|preheat\w*|equipment|deposits?)\b",
        nearby=2, compare=False,
    ),
    Rule(
        "canning-acid-vinegar-amount", ACIDIFICATION, ("volume_per_water", "volume"),
        require=r"\bvinegar\b", exclude=r"\b(?:wash|washing|preheat\w*|equipment|deposits?)\b",
        nearby=2, compare=False,
    ),
    Rule(
        "canning-acid-lemon-citric-amount", ACIDIFICATION, ("volume_per_water", "volume", "mass"),
        require=r"\b(?:lemon juice|citric acid)\b", nearby=2, compare=False,
    ),
    Rule(
        "canning-process-time", CANNING, ("duration",),
        require=PROCESSING,
        exclude=r"\b(?:preheat(?:ing)?|cool(?:ing)?|storage|store|thicken|prepar(?:e|ation))\b",
        nearby=1, compare=False,
    ),
    Rule(
        "cooking-safe-internal-temp", COOKING_TEMP, ("temperature",),
        require=r"\b(?:cook\w*|safe|minimum|temperature|heat meat)\b",
        exclude=r"\b(?:cann(?:er|ing|ed)|ovens?|room temperature|sous vide|trichinae|smokehouse|while thawing)\b",
        contexts=(COOK_CONTEXT,), measure=COOKING_READING,
    ),
    Rule(
        "cooking-safe-internal-temp", COOKING_CHART_PRODUCT, ("temperature",),
        contexts=(COOK_CONTEXT,), compare=False,
    ),
    Rule(
        "refrigerator-safe-temp", REFRIGERATOR, ("temperature",),
        require=COOL_STORAGE,
        exclude=r"\b(?:cook|power outage|power is out|thaw\w*|insulin|pens?|room temperature)\b",
        measure=rf"{REFRIGERATOR}[^;!?]*?(?=\s+and\s+(?:the\s+)?freezer\b|$)",
    ),
    Rule(
        "freezer-safe-temp", FREEZER, ("temperature",),
        require=COOL_STORAGE,
        exclude=r"\b(?:cook|power outage|power is out|thaw\w*|insulin|pens?|room temperature)\b",
        measure=rf"{FREEZER}[^;!?]*?(?=\s+and\s+(?:the\s+)?refrigerator\b|$)",
    ),
    Rule(
        "food-outage-storage-duration", OUTAGE, ("duration",),
        require=rf"(?=.*(?:{REFRIGERATOR}|{FREEZER}))(?=.*{PERISHABLE})",
        nearby=3, compare=False,
    ),
    Rule(
        "food-outage-discard-threshold", OUTAGE, ("temperature", "duration"),
        require=rf"(?=.*{PERISHABLE})(?=.*\b(?:above|warmer|over|discard|throw away)\b)",
        nearby=3, compare=False,
    ),
    Rule(
        "nuclear-sheltering-duration", NUCLEAR, ("duration",),
        require=STAY_SHELTERED,
        exclude=r"\b(?:responders?|reentr\w*|radiation readings?|working hours)\b",
        nearby=2, contexts=(SHELTER_SETTING, SHELTER_TIMING),
        measure=(
            rf"{STAY_SHELTERED}(?:(?!\b(?:planning|evacuat|communication)\w*\b).){{0,55}}?"
            r"\b(?:for|during)\b.{0,30}?\b(?:hours?|days?|weeks?)\b"
        ),
    ),
)
