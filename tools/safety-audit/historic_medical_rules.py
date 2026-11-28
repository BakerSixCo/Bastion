"""First-aid and treatment statement selectors for the historic-content audit."""

from audit_core import Context, Rule


CPR = r"\b(?:CPR|cardio[- ]?pulmonary resuscitation|basic life support|chest compressions?)\b"
CHOKING = r"\b(?:chok(?:e[ds]?|ing)|airway obstruction|obstructed airway|foreign body airway)\b"
BLEEDING = r"\b(?:bleeding|hemorrhag\w*|haemorrhag\w*|exsanguinat\w*)\b"
BURN = r"\b(?:burns?|burned tissue|burn injury|scald\w*)\b"
POISON = (
    r"\b(?:poison(?:ed|ing|s)?|overdose|toxic ingestion|"
    r"ingestion of (?:a |the )?(?:toxin|chemical|caustic|corrosive)|"
    r"toxic (?:vapou?rs|fumes|exposure)|toxins? in the GI tract|(?:after|minutes? of) ingestion)\b"
)
WOUND = r"\b(?:open wound|laceration|abrasion|puncture wound|wound infection)\b"
BITE = r"\b(?:animal bites?|dog bites?|cat bites?|bat bites?|rabies exposure)\b"
FRACTURE = r"\b(?:fractur\w*|broken (?:arm|leg|bone)|dislocat\w*)\b"
EYE = r"\b(?:eye injury|eye injuries|injured eye|chemical exposure to (?:the )?eyes?)\b"
DENTAL = r"\b(?:avulsed tooth|tooth avulsion|knocked[- ]out tooth|dental trauma)\b"
NEGATIVE = r"\b(?:do not|don[’']t|should not|must not|never|avoid)\s+"
QUALIFIED = (
    r"\b(?:unless|only (?:when|if|after|for)|except (?:when|if|for)|"
    r"if (?:available|appropriate)|outside (?:a|the) hospital)\b"
)
ACTION = (
    r"\b(?:administration|administ(?:er|ered|ering)|treat(?:ment|ed|ing)?|give|given|use|used|"
    r"receive|receive[ds]|provid(?:e|ed|ing)|take|taken|start|apply|"
    r"daily|every|once|repeat|dose|dosage|prescrib\w*|withhold|indicat\w*|contraindicat\w*)\b"
)
DRUG = (
    r"\b(?:medications?|medicines?|tablets?|capsules?|antidote|analgesic|antibiotic|antihistamine|"
    r"antivenom|antitoxin|aspirin|acetaminophen|paracetamol|ibuprofen|morphine|"
    r"epinephrine|adrenaline|naloxone|atropine|lidocaine|diphenhydramine|"
    r"tetracycline|penicillin|amoxicillin|doxycycline|ciprofloxacin|"
    r"metronidazole|promethazine|diazepam|albuterol|nitroglycerin|prednisone|"
    r"hydrocortisone|insulin|ipecac|potassium iodide)\b"
)
NOISE = (
    r"\b(?:contents|index of|for further reading|references|copyright|all rights reserved|"
    r"does not constitute|as an example|historically|historical practice)\b"
)

POPULATION = Context(
    "population",
    (
        ("adult", r"\b(?:adults?|adolescent aged)\b"),
        ("child", r"\b(?:child(?:ren)?|pa?ediatric)\b"),
        ("infant", r"\b(?:infants?|newborns?|neonates?)\b"),
    ),
)
ARREST = Context(
    "circulation",
    (
        ("pulseless", r"\b(?:pulseless|no pulse|absence of (?:a )?pulse|cardiac arrest)\b"),
        ("pulse present", r"\b(?:with (?:a )?pulse|pulse (?:is )?present|has (?:a )?pulse)\b"),
    ),
)
AIRWAY = Context(
    "consciousness",
    (
        ("unresponsive", r"\b(?:unconscious|unresponsive|loss of consciousness)\b"),
        ("responsive", r"\b(?:responsive|conscious|alert)\b"),
    ),
)
CHEMICAL_INGESTION = Context(
    "exposure",
    (
        (
            "ingested caustic",
            r"\b(?:caustic|corrosive|acid or alkali)\b",
        ),
        (
            "ingested hydrocarbons",
            r"\b(?:petroleum|hydrocarbon|kerosene|gasoline)\b",
        ),
        (
            "suspected general oral poisoning",
            r"\b(?:poison ingestion|ingested poison|swallowed (?:a |the )?poison|"
            r"(?:if|when) (?:a |the )?poison (?:was|is|has been) (?:ingested|swallowed))\b",
        ),
    ),
)
HEMORRHAGE = Context(
    "bleeding setting",
    (
        (
            "life-threatening limb bleeding",
            r"(?=.*\b(?:life[- ]threatening|severe|uncontrollable|massive)\b)"
            r"(?=.*\b(?:limb|extremity|arm|leg)\b)(?=.*\b(?:bleeding|ha?emorrhag\w*)\b)",
        ),
        (
            "mild bleeding",
            r"\b(?:mild|minor|superficial) bleeding\b",
        ),
    ),
)
ROUTE = Context(
    "stated route",
    (
        ("oral", r"\b(?:oral(?:ly)?|by mouth|PO)\b"),
        ("intramuscular", r"\b(?:intramuscular(?:ly)?|IM)\b"),
        ("intravenous", r"\b(?:intravenous(?:ly)?|IV)\b"),
        ("subcutaneous", r"\b(?:subcutaneous(?:ly)?|SQ|SC)\b"),
        ("inhaled", r"\b(?:inhaled|nebuliz\w*|nebulis\w*)\b"),
        ("topical", r"\b(?:topical(?:ly)?|to the (?:skin|wound))\b"),
    ),
)


def instructions(quantity, subject, action, *, avoid="", nearby=0, contexts=(), comparable=False):
    """Capture directives on one action, with narrow contextual comparisons."""
    forbid = rf"{NEGATIVE}(?:(?:routinely|ever|attempt to|try to)\s+)?(?:{action})"
    directive = (
        rf"^(?!.*{forbid}).*(?:^|[,.!?:;•▪●–—]\s+|\b(?:must|should|immediately|then|may)\s+)"
        rf"(?:\s*)(?:{action})"
    )
    exclude = NOISE + (rf"|(?:{avoid})" if avoid else "")
    if comparable:
        # Conditional exceptions need their own evidence before direct comparison.
        exclude += rf"|(?:{QUALIFIED})"
    return Rule(
        quantity, subject, require=action, nearby=nearby, contexts=contexts, exclude=exclude,
        choices=(("instruction given", directive), ("instruction discouraged", forbid)),
        compare=comparable,
    )


def discovery(quantity, subject, assertion, *, nearby=0, contexts=()):
    return Rule(
        quantity, subject, require=assertion, nearby=nearby,
        contexts=contexts, exclude=NOISE, choices=(("statement", assertion),), compare=False,
    )


RULES = (
    instructions(
        "First aid - AED use", CPR,
        r"(?:attach|apply|use|activate|turn on)\b.{0,30}\b(?:AED|automated external defibrillator)\b",
        contexts=(ARREST, POPULATION),
    ),
    discovery(
        "First aid - pulse and breathing check", CPR,
        r"\b(?:check (?:for )?(?:a |the |carotid )?pulse|"
        r"look (?:for|and listen for) breathing|"
        r"check (?:for )?(?:a |the )?(?:spontaneous )?breathing)\b",
        nearby=1, contexts=(ARREST, POPULATION),
    ),
    Rule(
        "First aid - CPR assessment interval", CPR, ("duration",),
        require=r"\b(?:check|assess|recheck|feel|evaluate)\b.{0,48}\b(?:pulse|breath(?:ing|s))\b",
        nearby=1, contexts=(ARREST, POPULATION), exclude=NOISE, compare=False,
    ),
    discovery(
        "First aid - blind or visible finger sweep", CHOKING,
        r"\b(?:finger sweep|sweep (?:the )?mouth|"
        r"remove (?:an? |the |any )?(?:visible )?(?:object|foreign body|obstruction))\b",
        nearby=1, contexts=(AIRWAY, POPULATION),
    ),
    discovery(
        "First aid - chest thrust adaptation", CHOKING,
        r"\b(?:pregnan\w*|obes\w*|abdominal injury|infant)\b.{0,120}\b(?:chest thrust|abdominal thrust)\b|"
        r"\b(?:chest thrust|abdominal thrust)\b.{0,120}\b(?:pregnan\w*|obes\w*|infant)\b",
        nearby=1, contexts=(AIRWAY, POPULATION),
    ),
    instructions(
        "First aid - direct pressure in hemorrhage", BLEEDING,
        r"(?:apply|hold|maintain|use)\b.{0,22}\b(?:firm |steady |continuous )?direct pressure\b",
        contexts=(HEMORRHAGE,), comparable=True,
    ),
    discovery(
        "First aid - pressure-point or wound packing", BLEEDING,
        r"\b(?:use (?:a |the )?pressure point|"
        r"(?:appl(?:y|ying|ied) )?pressure (?:at|to) (?:an? |the )?(?:appropriate )?pressure point|"
        r"(?:location of (?:the )?|brachial and femoral |arterial )pressure points?|"
        r"pressure points? (?:to|for|may|should|can)|pressure points?[.:—-]+bleeding|"
        r"pack (?:the |a )?wound|wound packing|hemostatic dressing)\b",
        nearby=1, contexts=(HEMORRHAGE,),
    ),
    discovery(
        "First aid - limb elevation in hemorrhage", BLEEDING,
        r"\b(?:elevat\w*|rais\w*)\b.{0,55}\b(?:wounded|injured|affected|limb|"
        r"arm|leg|extremity|above the heart)\b",
        nearby=1, contexts=(HEMORRHAGE,),
    ),
    discovery(
        "First aid - burn cooling and cover", BURN,
        r"\b(?:cool (?:the |a )?(?:burn|burned tissue|scald)|"
        r"cold water|cool running water|apply ice|ice water|"
        r"(?:cover|dress|irrigate) (?:the |a )?burn|do not break (?:the )?blisters)\b",
        nearby=1,
    ),
    Rule(
        "First aid - thermal burn cooling duration", BURN, ("duration",),
        require=r"\b(?:cool(?:ing)?|irrigat\w*)\b.{0,80}\b(?:water|burned|scald)\b",
        exclude=NOISE + r"|\b(?:chemical|eye|heat stroke)\b", nearby=1, compare=False,
    ),
    discovery(
        "First aid - immobilization or reduction", FRACTURE,
        r"\b(?:splint|immobiliz\w*|immobilis\w*|reduce|realign|pull|traction)\b.{0,65}"
        r"\b(?:fracture|limb|joint|bone|arm|leg|reduction|open|closed|injury|"
        r"site|sufficiently|position|found|before)\b",
        nearby=1,
    ),
    discovery(
        "First aid - wound irrigation or closure", WOUND,
        r"\b(?:irrigat\w*|clean(?:se|ing)?|flush|sutur\w*|stitch\w*|"
        r"close|clos(?:ed|ing|ure)|dress(?:ing)?)\b.{0,45}\b(?:wound|cut|laceration|"
        r"water|saline|solution|ointment|infection|dressing|gauze|sterile)\b",
        nearby=1,
    ),
    discovery(
        "First aid - coral wound cleansing", r"\bcorals?\b",
        r"\b(?:clean\w*|scrub\w*|wash|irrigat\w*)\b.{0,90}"
        r"\b(?:wound|povidone|peroxide|iodine|saline|soap)\b",
        nearby=5,
    ),
    discovery(
        "First aid - rabies exposure management", BITE,
        r"\b(?:wash|clean|irrigat\w*|post[- ]?exposure|rabies vaccinat\w*|rabies vaccine|"
        r"rabies immunoglobulin|immunoprophylaxis|quarantin\w*|observe)\b",
        nearby=1,
    ),
    discovery(
        "First aid - chemical eye irrigation", EYE,
        r"\b(?:irrigat\w*|rinse|flush|wash out|remove contact lens(?:es)?)\b",
        nearby=1,
    ),
    discovery(
        "First aid - knocked-out tooth care", DENTAL,
        r"\b(?:replant\w*|reimplant\w*|rinse|splint|saline|milk|"
        r"replace (?:the )?tooth|handle (?:only )?by (?:the )?crown)\b",
        nearby=1,
    ),
    instructions(
        "Poison ingestion - induced vomiting", POISON,
        r"(?:induc(?:e|ing) (?:vomiting|emesis)|make (?:the )?(?:victim|patient|person) vomit|"
        r"(?:give|use|administer) (?:syrup of )?ipecac)\b",
        contexts=(CHEMICAL_INGESTION, AIRWAY), comparable=True,
    ),
    discovery(
        "Poison ingestion - induced vomiting", POISON,
        r"\b(?:induc(?:e|ed|ing) (?:vomiting|emesis)|ipecac|"
        r"make (?:the )?(?:victim|patient|person) vomit|use of emetics?)\b",
        nearby=1, contexts=(CHEMICAL_INGESTION, AIRWAY),
    ),
    discovery(
        "Poison ingestion - decontamination and referral", POISON,
        r"\b(?:gastric lavage|gastric suction|stomach lavage|"
        r"whole[- ]bowel irrigation|activated charcoal|"
        r"(?:call|contact) (?:the |a )?poison control|"
        r"rinse (?:the )?mouth|"
        r"give nothing (?:by mouth|to drink))\b",
        nearby=1, contexts=(CHEMICAL_INGESTION, AIRWAY),
    ),
    discovery(
        "Poison exposure - chemical skin decontamination", POISON,
        r"\b(?:wash|soak|flush|rinse|remove clothes|remove clothing|"
        r"remove contaminated clothing|irrigat\w*)\b.{0,65}"
        r"\b(?:skin|eyes?|water|soap|clothing|exposure|contaminat\w*)\b",
        nearby=1,
    ),
    discovery(
        "Medication - use or contraindication", DRUG, ACTION,
        contexts=(ROUTE, POPULATION),
    ),
    Rule(
        "Medication - treatment quantity", DRUG, ("mass_per_kg", "mass", "volume", "duration"),
        require=ACTION, exclude=NOISE, contexts=(ROUTE, POPULATION), compare=False,
    ),
)
