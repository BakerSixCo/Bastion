"""Historical food, drinking-water, and field-sanitation comparison selectors."""

from audit_core import Context, NUM, Rule


# Keep distinct sinks and waste facilities in separate rows. Distance from a
# groundwater source is different from distance from kitchens or billeting.
LATRINE = r"\b(?:field latrines?|latrine (?:facilities|pits?)|locate latrines?|placements? of latrines?|latrines?\s+(?:must be|are not dug|should be cleaned))\b"
GROUNDWATER = r"\b(?:unit )?ground[- ]?water sources?\b"
FOOD_SERVICE = r"\bunit food[- ]service facilities\b"
BILLETING = r"\bbilleting\b"
LENGTH = rf"{NUM}\s*(?:feet|foot|ft\.?|met(?:er|re)s?|m)\b"
AT_LEAST = r"(?:at least|(?:a )?minimum of|no less than)\s+"
LATRINE_PIT = r"\b(?:latrines?|latrine pits?)\b.{0,80}\b(?:ground[- ]?water (?:level|table)|pit contents? .{0,35}drain into)\b"

WELL = r"\b(?:household wells?|private wells?|domestic wells?|well (?:water|tested|system))\b"
WELL_TEST = r"\b(?:test your well water|have the well tested|test(?:ed|ing) (?:your |the )?(?:well|well water))\b"
AFTER_FLOOD = r"\b(?:after (?:a |the )?flood|flooded|floodwater)\b"
WELL_USE = r"\b(?:drink|use|consume)\b.{0,75}\b(?:water|well)\b"

PRESERVED_FOOD = r"\b(?:home[- ]cann(?:ed|ing)|canned foods?|jars?|cans?|preserves?)\b"
BAD_CONTAINER = r"\b(?:spoiled|spoilage|suspect(?:ed)?|bulging|leaking|broken seal|unsealed|spurts?|cloudiness)\b"
FOOD_HANDLING = (
    r"\b(?:handling raw (?:meat|poultry|fish|seafood|eggs?)|"
    r"(?:meat|poultry|fish|egg|food) preparation|while preparing food)\b"
)
HAND_WASH = r"\bwash(?:ing)? (?:your |the )?hands\b"
CARCASS = r"\b(?:carcass(?:es)?|post[- ]?slaughter|postmortem)\b"
CARCASS_PRODUCT = Context(
    "animal",
    (
        ("beef", r"\b(?:beef|cattle|steer|bovine)\b"),
        ("pork", r"\b(?:pork|hog|swine)\b"),
        ("lamb or mutton", r"\b(?:lamb|mutton|sheep)\b"),
        ("poultry", r"\b(?:poultry|chicken|turkey)\b"),
    ),
    nearby=2,
)
CORE_CHILL = (
    r"\bchill(?:ed|ing)?\b.{0,100}\b"
    r"(?:internal|deep[- ]muscle|core)\s+tem(?:-\s*)?perature\b"
)
PEST_CONTROL = r"\b(?:insect(?:s| eggs)?|moths?|pests?|pasteuri[sz]\w*)\b"
DRIED_FOOD = r"\b(?:dried foods?|(?:drying|dried) fruits?|home[- ]dried|dehydrat\w+|food drying)\b"
DRIED_PRODUCT = Context(
    "product",
    (
        ("fruit", r"\b(?:fruits?|bananas?|papayas?)\b"),
        ("vegetables", r"\bvegetables?\b"),
        ("beans or legumes", r"\b(?:beans?|legumes?)\b"),
        ("grain", r"\b(?:grains?|maize|wheat|rice|sorghum|barley)\b"),
        ("jerky", r"\bjerky\b"),
    ),
    nearby=1,
)
DRINKING_WATER = r"\b(?:drinking water|potable water|water safe (?:for drinking|to drink))\b"
WATER_STORAGE = r"\b(?:stored (?:drinking )?water|emergency water supplies|containers? of water)\b"
DRINKING_CONTAMINANT = r"\b(?:heavy metals|fuels?|toxic chemicals|other chemicals|salts?)\b"


def siting_rule(quantity, endpoint):
    """Select only the minimum attached to the named endpoint."""
    return Rule(
        quantity, LATRINE, ("length",),
        require=endpoint,
        nearby=1,
        measure=rf"(?P<value>{AT_LEAST}{LENGTH})(?=[^;,.]{{0,46}}\bfrom\s+(?:any |the )?{endpoint})",
    )


RULES = (
    siting_rule("field latrine distance from food service", FOOD_SERVICE),
    siting_rule("field latrine distance from unit groundwater", GROUNDWATER),
    siting_rule("field latrine distance from billeting", BILLETING),
    Rule(
        "field latrine pit at groundwater level", LATRINE,
        require=LATRINE_PIT, nearby=2,
        choices=(
            ("avoid contact", r"\b(?:do not dig|must not be dug|are not dug|never dig)\b"),
            ("allow contact", r"\b(?:can|may|permitted to) be dug(?: down)? to the ground[- ]?water level\b"),
        ),
    ),
    Rule(
        "field latrine cleaning interval", LATRINE,
        require=r"\b(?:latrines?|latrine facilities)\s+(?:\w+ ){0,3}cleaned\b",
        nearby=1,
        choices=(
            ("daily", r"\b(?:daily|once a day|every day)\b"),
            ("weekly", r"\b(?:weekly|once a week|every week)\b"),
        ),
    ),
    Rule(
        "household well routine testing frequency", WELL,
        require=WELL_TEST, nearby=2, exclude=AFTER_FLOOD + r"|\b(?:field|military|tactical) wells?\b",
        choices=(
            ("annual", r"\b(?:once (?:a|each|per) year|every year|annually|yearly)\b"),
            ("twice yearly", r"\b(?:twice (?:a|each|per) year|every six months|every 6 months)\b"),
        ),
    ),
    Rule(
        "household well use after flooding", WELL, require=WELL_USE, nearby=3,
        contexts=(Context("condition", (("flooded", AFTER_FLOOD),), nearby=2),),
        choices=(
            ("withhold until tested or cleared", rf"\b(?:do not|never|avoid)\s+{WELL_USE}.{{0,90}}\buntil\b"),
        ),
    ),
    Rule(
        "chemical contamination in drinking water and boiling", DRINKING_WATER,
        require=rf"(?=.*\bboil(?:ing)?\b)(?=.*{DRINKING_CONTAMINANT})",
        nearby=2,
        choices=(
            ("boiling does not remove chemical contaminants",
             rf"\bboil(?:ing)?\b.{{0,34}}\b(?:does not|will not|cannot)\s+"
             rf"(?:destroy|remove|eliminate)\b.{{0,84}}{DRINKING_CONTAMINANT}"),
            ("boiling removes chemical contaminants",
             rf"^(?!.*\b(?:not|cannot|fail|ineffectiv\w*)\b).*\bboil(?:ing)?\b.{{0,34}}"
             rf"\b(?:destroy|remove|eliminate)\w*\b.{{0,84}}{DRINKING_CONTAMINANT}"),
        ),
    ),
    Rule(
        "emergency stored water replacement interval", WATER_STORAGE,
        require=r"\b(?:replac\w*|rotat\w*|discard)\b", nearby=1,
        exclude=r"\b(?:filter|commercially bottled|filter cartridge|after opening)\b",
        choices=(
            ("six months", r"\b(?:every|after|at least every) (?:six|6)[ -]months\b"),
            ("one year", r"\b(?:every|after|at least every) (?:one|1)[ -]year\b|\bannually\b"),
        ),
    ),
    Rule(
        "suspected spoilage in canned food and tasting", PRESERVED_FOOD,
        require=rf"(?=.*{BAD_CONTAINER})(?=.*\btast(?:e|ing)\b)", nearby=2,
        choices=(
            ("do not taste", r"\b(?:do not|never|avoid)\s+(?:even )?tast(?:e|ing)\b"),
            ("taste to test or check", r"^(?!.*\b(?:not|never|avoid)\b).*\btaste\b.{0,28}\bto (?:test|check)\b"),
        ),
    ),
    Rule(
        "hand washing in raw food preparation", FOOD_HANDLING, require=HAND_WASH, nearby=1,
        choices=(
            ("wash hands", rf"^(?!.*\b(?:not|never)\s+{HAND_WASH}).*{HAND_WASH}"),
            ("do not wash hands", rf"\b(?:do not|never)\s+{HAND_WASH}"),
        ),
    ),
    Rule(
        "post-slaughter carcass internal chilling temperature", CARCASS,
        ("temperature",), require=CORE_CHILL, nearby=1,
        contexts=(CARCASS_PRODUCT,), measure=rf"{CORE_CHILL}.{{0,45}}",
    ),
    Rule(
        "post-slaughter carcass internal chilling deadline", CARCASS,
        ("duration",), require=CORE_CHILL, nearby=1, contexts=(CARCASS_PRODUCT,),
        measure=rf"{CORE_CHILL}.{{0,90}}\bwithin\s+(?P<value>{NUM}\s*(?:hours?|days?))\b",
    ),
    Rule(
        "dried food moisture content before storage", DRIED_FOOD,
        ("concentration",), nearby=2, contexts=(DRIED_PRODUCT,),
        require=r"\b(?:dried|dry) (?:foods?|fruits?|vegetables?|grains?|legumes?)\s+moisture\s+content\b",
        measure=(
            rf"\b(?:dried|dry) (?:foods?|fruits?|vegetables?|grains?|legumes?)\s+moisture\s+content"
            rf"[\s:]*(?P<value>{NUM}(?:\s*[-–—]\s*{NUM})?\s*(?:%|percent))"
        ),
    ),
    Rule(
        "dried fruit firmness before storage", DRIED_FOOD, nearby=2,
        require=r"\b(?:dried|dry) fruits?\b(?:\s+is|\s+are|\s+should be|\s+will be)\b",
        choices=(
            ("pliable or leathery", r"\b(?:leathery|pliable)\b"),
            ("brittle or crisp", r"\b(?:brittle|crisp)\b"),
        ),
    ),
    Rule(
        "dried food post-processing insect treatment duration", DRIED_FOOD,
        ("duration",), require=PEST_CONTROL, nearby=3,
        contexts=(
            DRIED_PRODUCT,
            Context("purpose", (("insect control", r"\b(?:insects?|insect eggs|moths?|pests?)\b"),), nearby=2),
            Context("operation", (
                ("heat for pest control", r"\b(?:pasteuri[sz]\w*|oven|heat)\b"),
                ("freeze for pest control", r"\bfreez\w*\b"),
            )),
        ),
        measure=rf"(?P<value>{NUM}(?:\s*[-–—]\s*{NUM})?\s*(?:min(?:ute)?s?|hours?|days?))\b",
    ),
)
