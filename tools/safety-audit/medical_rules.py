"""Subject, measurement and context patterns for medical source evidence."""

from audit_core import Context, NUM, Rule


CPR = r"\b(?:CPR|cardio[- ]?pulmonary resuscitation|basic life support|chest compressions?|compression (?:rate|depth|to ventilation))\b"
CHOKING = r"\b(?:chok(?:e[ds]?|ing)|(?:obstructed|blocked) airway|airway obstruction)\b"
THRUST = r"(?:abdominal|sub[- ]?diaphragmatic) thrusts?"
BLOWS = r"\bback blows?\b"
CHILD = r"\b(?:child(?:ren)?|pa?ediatric|infants?|newborns?|neonat\w*)\b"
ADULT = r"\badults?\b"
CALC = r"(?:[<>≤≥~]\s*)?(?:\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?|\.\d+|one|two|three|four|five|six|seven|eight|nine|ten|twelve|fifteen|twenty|thirty|sixty|ninety)"
AMOUNT = rf"{CALC}(?:\s*(?:to|[-–—])\s*{CALC})?\s*[- ]?\s*(?:g|mg|gms?|grams?|milligrams?)\b"
TIME = rf"{CALC}\s*(?:hours?|hrs?|minutes?|mins?)\b"
DAILY = r"(?:per day|a day|daily|(?:per|in) 24[- ]hours?)"
MAXIMUM = r"(?:max(?:imum)?(?:\s+(?:adult|daily|total|safe|dose|dosage)){0,3}(?:\s+of)?|(?:do not|never|should not) exceed|limit\w*[^.;]{0,35}\bto)"
CBC = r"\b(?:back blows?|(?:abdominal|chest|sub[- ]?diaphragmatic) thrusts?|Heimlich|rescue breath(?:ing|s)?|CPR|chest compressions?|finger sweep\w*)\b"
SNAKE = r"\b(?:snake[- ]?bites?|snake venom|envenomation site|bitten limb)\b"

AGE = Context(
    "population",
    (
        ("neonate", r"\b(?:newborns?|neonat\w*)\b"),
        ("infant", r"\binfants?\b"),
        ("child", r"\b(?:child(?:ren)?|pa?ediatric)\b"),
        ("adult or general", ADULT),
    ),
    default="adult or general",
)
CPR_CONTEXT = (
    AGE,
    Context(
        "arrest setting",
        (
            ("drowning", r"\b(?:near[- ]?)?drown\w*|\bsubmersion\b"),
            ("hypothermia", r"\bhypothermi\w*\b"),
            ("airway obstruction", CHOKING),
            ("traumatic arrest", r"\btraumatic (?:cardiac )?arrest\b"),
        ),
        default="general manual resuscitation",
        nearby=2,
    ),
)
RESCUERS = Context(
    "rescuers",
    (
        ("two rescuers", r"\b(?:two|2)[- ](?:rescuers?|person|man)\b"),
        ("one rescuer or unqualified", r"\b(?:one|1|single)[- ](?:rescuers?|person|man)\b|\bperforming CPR alone\b"),
    ),
    default="one rescuer or unqualified",
)
CHOKING_AGE = Context(
    "population",
    (
        ("pregnancy or abdominal-thrust contraindication", r"\bpregnan\w*|\bmarkedly obese\b|\babdominal wound\b"),
        ("adult or general", ADULT),
        ("child/infant", CHILD),
    ),
    default="adult or general",
)
CHOKING_STATE = Context(
    "consciousness",
    (
        ("unconscious", r"\bunconscious\b|\bunresponsive\b|\bloses consciousness\b"),
        ("conscious", r"\bconscious\b|\bunable to (?:speak or cough|cough or speak)\b"),
    ),
    nearby=3,
)
TOURNIQUET_CONDITIONS = (
    Context(
        "setting",
        (
            ("venomous bite", SNAKE),
            ("venous access", r"\b(?:phlebotomy|venipuncture|blood draw|IV access|catheter insertion)\b"),
        ),
        default="emergency limb hemorrhage",
    ),
)
DRUG_ROUTE = Context(
    "route",
    (
        ("intranasal", r"\b(?:intranasal|nasal spray)\b"),
        ("intramuscular", r"\b(?:intramuscular\w*|I\.?M\.?)\b"),
        ("intravenous", r"\b(?:intravenous\w*|I\.?V\.?)\b"),
        ("subcutaneous", r"\b(?:subcutaneous\w*|S[QC])\b"),
        ("oral", r"\b(?:oral|P\.?O\.?)\b"),
    ),
)
NEGATIVE = r"\b(?:do not|never|avoid|contraindicated)\b"
REF = r"\b(?:doi|et al|guidelines?: references)\b|\b(?:Med|Surg|Resuscitation) \d{4}[;:]"


def daily_max(label, drug):
    """Select the limit rather than the strengths and administration intervals."""
    return Rule(
        f"{label} adult daily maximum",
        rf"\b(?:{drug})\b",
        ("mass",),
        require=DAILY,
        exclude=CHILD,
        measure=rf"(?:\b(?:{drug})\b[^.;]{{0,120}}?{MAXIMUM}|{MAXIMUM}(?=\s*[:=]?\s*{AMOUNT}\s+(?:total\s+)?(?:{drug})\b))\s*[:=]?\s*(?P<value>{AMOUNT})",
        contexts=(
            AGE,
            Context(
                "setting",
                (
                    ("maternity", r"\b(?:woman|women|postpartum|breast[- ]?feeding|lactat\w*|pregnan\w*)\b"),
                    ("prescription only", r"\b(?:prescription|under (?:medical|physician) supervision)\b"),
                    ("over the counter", r"\b(?:OTC|over[- ]the[- ]counter)\b"),
                ),
                default="general or unlabeled",
            ),
        ),
    )


def snake_rule(action, action_pattern):
    return Rule(
        f"Snakebite first aid - {action}",
        SNAKE,
        require=action_pattern,
        nearby=2,
        choices=(
            ("discouraged", rf"{NEGATIVE}[^.;]{{0,75}}(?:{action_pattern})"),
            ("recommended", rf"^(?!.*(?:{NEGATIVE}|\bunless\b|\bcontroversial\b)).*\b(?:use|apply|perform)\b[^.;]{{0,30}}(?:{action_pattern})"),
        ),
        exclude=REF + r"|\b(?:snake is primarily|already (?:applied|in place)|remove (?:it|the tourniquet)|at the facility)\b",
        contexts=(
            Context(
                "venom setting",
                (
                    ("neurotoxic or specified snake", r"\b(?:neurotoxic|elapid|pit[- ]viper|cobra|sea snake)\b"),
                ),
                default="general first aid",
            ),
        ),
    )


RULES = (
    Rule(
        "CPR compression-to-ventilation ratio",
        CPR,
        ("ratio",),
        require=r"\b(?:compressions?|ventilations?|rescue breaths?|CPR)\b",
        exclude=REF + r"|\b(?:heart block|epinephrine|section)\b",
        nearby=1,
        measure=rf"\b(?:{NUM}\s*:\s*{NUM}|ratio of compressions? to ventilations? is\s+{NUM}\s+to\s+{NUM}|{NUM}\s+(?:chest\s+)?compressions?\s+(?:to|and|then|followed by|for)\s+{NUM}\s+(?:rescue\s+)?(?:breaths?|ventilations?))\b",
        contexts=CPR_CONTEXT + (RESCUERS,),
    ),
    Rule(
        "CPR compression depth",
        CPR,
        ("length",),
        require=r"\b(?:compression depth|compress(?:ion|ing)?\b[^.]{0,105}\b(?:deep|depth)|chest\b[^.]{0,65}\b(?:deep|depth))\b",
        exclude=REF,
        contexts=CPR_CONTEXT,
    ),
    Rule(
        "CPR compression depth",
        CPR,
        require=r"\b(?:deep|depth)\b",
        nearby=2,
        choices=(
            ("fraction of chest depth", r"\b(?:one[- ]third|one[- ]?half|\d/\d)\b[^.]{0,55}\b(?:depth|diameter)\b"),
        ),
        contexts=CPR_CONTEXT,
        compare=False,
    ),
    Rule(
        "CPR compression rate",
        CPR,
        ("compression_rate",),
        require=r"\bcompressions?\b",
        exclude=REF,
        contexts=CPR_CONTEXT,
    ),
    Rule(
        "CPR initial intervention order",
        r"\b(?:CPR|cardiac arrest|cardio[- ]?pulmonary resuscitation|drowning)\b",
        nearby=3,
        choices=(
            ("breaths first", r"\b(?:ventilation[- ]first|breaths?[- ]first|(?:begin|start|initiat\w*)\b[^.;]{0,50}\b(?:rescue breathing|rescue breaths?|ventilations?)|(?:rescue breathing|rescue breaths?|ventilations?)\s+(?:first|before(?:\s+\w+){0,3}\s+compressions?))\b"),
            ("compressions first", r"\b(?:compression[s]?[- ]first|(?:begin|start|initiat\w*)\b[^.;]{0,50}\bchest compressions?|chest compressions?\s+(?:first|before(?:\s+\w+){0,3}\s+(?:ventilation|breaths?)))\b"),
            ("rescue-breath step documented", r"\bgiving rescue breaths?\s*\(\d+\)\s*to non[- ]breathing victim\b"),
        ),
        exclude=REF + r"|\bdo not begin\b|\bpulse but no breathing\b",
        contexts=CPR_CONTEXT,
        compare=False,
    ),
    Rule(
        "Choking, conscious",
        rf"{CHOKING}|{THRUST}",
        require=BLOWS,
        nearby=3,
        exclude=r"\b(?:infants?|pregnan\w*|unresponsive)\b",
        choices=(
            ("back blows before abdominal thrusts", rf"\bprior to applying {THRUST}\b[^.;]{{0,75}}{BLOWS}|{BLOWS}[^.;]{{0,25}}\b(?:followed by|then)\s+{THRUST}\b"),
            ("abdominal thrusts before back blows", rf"\b{THRUST}\s+(?:then|followed by)\s+{BLOWS}"),
        ),
        contexts=(CHOKING_AGE,),
    ),
    Rule(
        "Choking, conscious",
        CHOKING,
        require=CBC,
        nearby=2,
        choices=(
            ("back-blow step documented", BLOWS),
            ("abdominal-thrust step documented", THRUST),
            ("chest-thrust step documented", r"\bchest thrusts?\b"),
        ),
        contexts=(CHOKING_AGE, CHOKING_STATE),
        compare=False,
    ),
    Rule(
        "Choking, unconscious",
        CHOKING,
        nearby=4,
        require=r"\b(?:CPR|rescue breath(?:ing|s)?|chest compressions?|thrusts?|finger sweep\w*)\b",
        choices=(
            ("CPR approach documented", r"\b(?:follow relevant CPR protocols?|(?:perform|start|begin)(?:\s+\w+){0,4}\s+CPR)\b"),
            ("rescue-breath step documented", r"\b(?:attempt(?:ing)? (?:to )?(?:perform )?rescue breath(?:ing|s)?|and perform rescue breathing)\b"),
            ("obstruction-removal step documented", r"\b(?:perform|performing|repeat)(?:\s+\w+){0,5}\s+(?:thrusts?|finger sweep\w*)\b"),
        ),
        contexts=(CHOKING_AGE, CHOKING_STATE),
        compare=False,
    ),
    Rule(
        "Tourniquet timed release interval",
        r"\btourniquets?\b",
        ("duration",),
        require=r"\b(?:loosen|releas)\w*\b",
        measure=rf"\bevery\s+(?:about\s+)?{TIME}",
        contexts=TOURNIQUET_CONDITIONS,
    ),
    Rule(
        "Tourniquet timed release interval",
        r"\btourniquets?\b",
        ("duration",),
        require=r"\b(?:loosen|releas)\w*\b",
        measure=rf"\b(?:loosen|release)\w*[^.;]{{0,72}}\bafter\s+{TIME}",
        contexts=TOURNIQUET_CONDITIONS + (
            Context("schedule", (), default="one initial release"),
        ),
        compare=False,
    ),
    Rule(
        "Tourniquet duration and conversion",
        r"\btourniquets?\b",
        ("duration",),
        require=r"\b(?:conver\w*|if bleeding can be controlled)\b",
        exclude=SNAKE,
        measure=rf"\b(?:within|in less than)\s+{TIME}",
        nearby=2,
        contexts=TOURNIQUET_CONDITIONS + (
            Context("threshold", (), default="early conversion target, if bleeding controlled"),
        ),
    ),
    Rule(
        "Tourniquet duration and conversion",
        r"\btourniquets?\b",
        ("duration",),
        require=r"\b(?:conver\w*|do not remove)\b",
        exclude=SNAKE,
        measure=rf"\bbefore\s+{TIME}|\bmore than\s+{TIME}",
        nearby=1,
        contexts=TOURNIQUET_CONDITIONS + (
            Context("threshold", (), default="late conversion/removal cutoff"),
        ),
    ),
    Rule(
        "Tourniquet duration and conversion",
        r"\btourniquets?\b",
        ("duration",),
        require=r"\b(?:conver\w*|remov\w*|loosen\w*|releas\w*|left in place|in place up to)\b",
        exclude=SNAKE,
        measure=TIME,
        nearby=1,
        contexts=TOURNIQUET_CONDITIONS,
        compare=False,
    ),
    Rule(
        "Tourniquet routine loosening",
        r"\btourniquets?\b",
        require=r"\b(?:loosen|releas)\w*\b",
        exclude=SNAKE + r"|\b(?:injection|clamp|venipuncture)\b",
        choices=(
            ("scheduled", r"\b(?:loosen|releas)\w*[^.;]{0,75}\b(?:after|every)\s+(?:about\s+)?(?:\d+|\w+)\s+(?:minutes?|hours?)\b"),
            ("only under authority or exception", r"\b(?:do not loosen|released only by medical personnel|tight until ordered to be loosened)\b"),
        ),
        contexts=TOURNIQUET_CONDITIONS,
        compare=False,
    ),
    Rule(
        "Potassium iodide dose by age",
        r"\b(?:potassium iodide|KI)\b",
        ("mass",),
        require=r"\b(?:neonat\w*|newborns?|infants?|children|adolescents?|adults?|pregnant|lactating)\b",
        exclude=r"\b(?:tablet strengths?|tablet equivalents?|recommended at that time|Chernobyl accident|doses? of KI in Poland)\b",
        nearby=1,
        measure=rf"\b(?:dose(?:s| is| of| as standard)?|receiv\w*|recommended)\b[^.;]{{0,80}}?{AMOUNT}",
        contexts=(
            Context(
                "population",
                (
                    ("neonate / first month", r"\b(?:neonat\w*|newborns?|first month)\b"),
                    ("infant", r"\binfants?\b"),
                    ("adult-sized adolescent", r"\badolescents?\b[^.;]{0,70}\b(?:adult size|70\s*kg)\b"),
                    ("adolescent", r"\badolescents?\b"),
                    ("school-age child", r"\bschool[- ]?age\b"),
                    ("child, unspecific age", r"\bchildren\b"),
                    ("pregnant or lactating adult", r"\b(?:pregnant|lactating)\b"),
                    ("adult", ADULT),
                ),
            ),
        ),
        compare=False,
    ),
    Rule(
        "Activated charcoal dose",
        r"\b(?:activated charcoal|charcoal, activated)\b",
        ("mass",),
        require=r"\b(?:administer|give|taking|dose|dosage)\w*\b",
        exclude=CHILD + r"|\b(?:tablets?|granules|magnesium sulfate|making activated charcoal|activated charcoal per kilogram)\b|\b(?:mg|g|gram)s?\s*/\s*kg\b",
        nearby=0,
        measure=rf"(?:(?:about\s+|approximately\s+)?{AMOUNT}(?:\s*\([^)]{{0,35}}\))?\s+of\s+activated charcoal|activated charcoal(?:\s*[-–—:])?\s+(?:recommended )?dosage is\s+{AMOUNT})",
        contexts=(
            AGE,
            Context(
                "indication",
                (("ingestion poisoning", r"\b(?:ingest\w*|swallow\w*|oral poisoning)\b"),),
                nearby=2,
            ),
        ),
    ),
    Rule(
        "Adult anaphylaxis epinephrine dose",
        r"\b(?:anaphyla\w*|severe allergic reaction)\b",
        ("mass",),
        nearby=2,
        require=r"\b(?:epinephrine|adrenaline)\b",
        exclude=REF + r"|\b(?:pretreatment|pre[- ]?treatment|prior to (?:antivenom|infusion)|cardiac arrest|fully[- ]stocked|kit contents)\b",
        measure=rf"(?:\b(?:epinephrine|adrenaline)\b[^.;]{{0,75}}?|(?={AMOUNT}(?:\s*\[[^]]{{0,55}}\])?(?:\s+of)?(?:\s+1\s*:\s*[\d,]+)?\s+(?:epinephrine|adrenaline)\b))(?P<value>{AMOUNT})(?!\s*/\s*kg)",
        contexts=(
            Context(
                "population",
                (
                    ("adult", r"\badult dose\b|\d+\s*mg\s*\[.*\bpa?ediatric"),
                    ("pediatric", r"^(?!.*\badult dose\b)(?!.*\d+\s*mg\s*\[).*\b(?:pa?ediatric|children|infant)\b"),
                ),
            ),
            Context(
                "route",
                (
                    ("intramuscular", rf"\b(?:epinephrine|adrenaline)\s+intramuscular\w*|\badult dose\s*[:=]?\s*{AMOUNT}\s+IM\b"),
                ),
            ),
            Context(
                "setting",
                (
                    ("antivenom reaction", r"\b(?:antivenom|antivenin)\b"),
                    ("maternity", r"\b(?:woman|women|obstetric|pregnan\w*)\b"),
                ),
                default="general anaphylaxis",
                nearby=3,
            ),
        ),
    ),
    Rule(
        "Naloxone dose",
        r"\b(?:naloxone|narcan)\b",
        ("mass", "mass_per_kg"),
        require=r"\b(?:naloxone|narcan)\b",
        exclude=r"\b(?:dilute|vials?|ampoules?|inventory|hypothermi\w*)\b|\bmg\s*/\s*m[lL]\b",
        measure=rf"\b(?:naloxone|narcan)\b(?:\s*\([^)]{{0,12}}\))?\s*[,:(=]?\s*{AMOUNT}(?:\s*/\s*(?:\d+\s+)?kg)?",
        contexts=(
            AGE,
            DRUG_ROUTE,
            Context(
                "indication",
                (
                    ("opioid overdose", r"\b(?:opioid|opiate|fentanyl|narcotic)\w*\b[^.]{0,45}\b(?:overdose|antagonist|intoxication|toxic\w*)\b"),
                    ("procedural reversal", r"\b(?:residual effects|reversal of|after vital signs|postpartum|at birth)\b"),
                ),
                nearby=1,
            ),
        ),
    ),
    daily_max("Acetaminophen", "acetaminophen|paracetamol"),
    daily_max("Ibuprofen", "ibuprofen"),
    snake_rule("tourniquet", r"\btourniquets?\b"),
    snake_rule("ice", r"\b(?:ice|cryotherapy)\b"),
    snake_rule("cutting", r"\b(?:cut(?:ting)?|incis\w*|incise)\b"),
    snake_rule("suction", r"\b(?:suck\w*|suction)\b"),
)
