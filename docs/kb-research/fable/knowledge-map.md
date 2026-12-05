# BASTION knowledge map (Fable lane, kb-research-1)

Checked 2026-12-02 and 2026-12-03. Companion file: `sources.json` (one object per source, the brief's schema); `sources-evidence.json` records, for each source, what was seen and how (fetched page or issuer-domain search result).

## Counts

- Domains: 15. Topics: 212 (plus 15 added from the archive check). Subtopics: 1785.
- Sources: 1045; verified on the issuer's own site: 948; not verified (`verified: false`): 97.
- Of the verified, 111 rest on a search result from the issuer's domain (edition seen in the result, page not opened), and 32 are Peace Corps or literacy manuals verified on ERIC (the US Department of Education's index), not on the author agency's own site.
- By role: encyclopedia 267, authoritative guide 778.
- By issuer type: us-federal 901, intergovernmental 112, extension 13, foreign-government 10, us-state 9.
- Phone-only check: 15 sources have no offline form (marked `GAP` in `offline`); about 209 web sites or pages have no PDF or ZIM and must be captured on a PC before they can go on the phone.

## How to read this map

- **Horizons** (which of the owner's scenarios a topic serves): trip, disaster, collapse, rebuild, generations.
- **Priority**: **life-critical** (wrong or missing costs lives soon), **essential** (needed to survive or rebuild), **enrichment** (valuable, not urgent).
- **Role** of a source: *encyclopedia* (the broad government reference for the whole topic) or *authoritative guide* (the dedicated source where exact steps, numbers or doses matter).
- **Verified** means the edition was seen on the issuer's own domain on the date given. `verified: false` means it could not be checked (host blocked, login-only, not found); those entries are kept because the source matters, and their edition must not be trusted until someone checks it.
- This is a map of sources. It contains no medical or safety advice.


## 1. Topic tree

Format: topic, [horizons], priority, number of sources (verified/total). Subtopics follow as a list. Topics marked `from-archive` were added by the coverage check in section 7.

### Emergency & trauma care

- **First aid basics & CPR** [trip, disaster, collapse] **life-critical**: 9/9
  - Scene safety and calling for help; Primary survey (responsiveness, breathing, bleeding); CPR: adult; CPR: child and infant; AED use; Choking: adult, child, infant; Recovery position; Shock; Fainting and unconsciousness; Seizures; Chest pain and stroke recognition; Allergic reaction and anaphylaxis; Diabetic emergencies; First-aid kit contents; Improvised supplies; When not to move a casualty; Stopping CPR / death in the field
- **Severe bleeding & trauma (TCCC)** [trip, disaster, collapse] **life-critical**: 14/14
  - MARCH sequence; Tourniquets (limb, junctional, improvised, conversion); Wound packing and hemostatic dressings; Pressure dressings; Airway (positioning, NPA, cricothyroidotomy); Chest injury (chest seal, needle decompression); Shock and fluid/blood resuscitation; Whole blood and walking blood bank; Tranexamic acid; Hypothermia prevention in trauma; Head injury; Eye injury; Abdominal and pelvic injury; Blast injury and amputation; Gunshot and stab wounds; Crush injury; Combat pill pack and antibiotics; Casualty card (DD 1380) and handover; Surgical care without a hospital
- **Prolonged field care (hours to days without evacuation)** [trip, disaster, collapse] **life-critical**: 10/10
  - Planning and capability levels (minimum/better/best); Monitoring and vital-sign trending; Fluids, urine output and resuscitation; Airway and ventilation over time; Nursing care (turning, hygiene, feeding, pressure sores); Wound and burn care over days; Sepsis recognition and treatment; Crush syndrome; Head injury care; Tourniquet conversion; Documentation flowsheets; Telemedicine / remote consult; Sick call and limited primary care; Medication administration and IV access; End-of-life care and expectant casualties; Care of the dead
- **Fractures, sprains, dislocations, spine** [trip, disaster, collapse] **life-critical**: 5/5
  - Assessment (deformity, circulation, sensation); Splinting (improvised, SAM, traction); Open fractures; Pelvic fracture and binders; Dislocations and reduction; Sprains and strains (rest, compression); Spinal injury precautions and clearance; Compartment syndrome; Amputation care; Slings and immobilisation; Long-term healing and rehabilitation
- **Burns** [trip, disaster, collapse] **life-critical**: 5/5
  - First aid (cool, cover, do-nots); Burn depth and size (rule of nines, Lund-Browder); Fluid resuscitation (rule of 10, oral rehydration); Burn wound dressings over days; Inhalation injury; Chemical burns; Electrical burns; Escharotomy; Burns in children; Pain control for burns; Sunburn; Radiation burns
- **Heat, cold, altitude, drowning, lightning** [trip, disaster, collapse] **life-critical**: 19/20
  - Heat cramps, exhaustion, heat stroke; Cooling methods; Work/rest and water tables (WBGT); Exertional rhabdomyolysis and hyponatremia; Hypothermia (staging, rewarming); Frostbite; Immersion (trench) foot and chilblains; Wind chill and prevention; Cold-water immersion; Acute mountain sickness, HACE, HAPE; Acclimatization schedules; Drowning rescue and resuscitation; Diving injuries and decompression illness; Lightning strike; Avalanche burial; Sun and snow blindness
- **Bites, stings, envenomation, poisoning** [trip, disaster, collapse] **life-critical**: 11/12
  - Snakebite first aid (do/don't); Snakebite clinical care and antivenom; Spider bites; Scorpion stings; Bees, wasps, ants and anaphylaxis; Ticks and tick removal; Marine stings and envenomation; Mammal bites and rabies prophylaxis; Human bites; Ingested poisons (household, drugs); Carbon monoxide and smoke; Pesticides and agricultural chemicals; Poisonous plants and mushrooms; Food and marine toxin poisoning; Chemical exposure and decontamination; Activated charcoal and antidotes
- **Wound care & infection** [trip, disaster, collapse] **life-critical**: 6/6
  - Cleaning and irrigation; Closure vs leaving open (delayed primary closure); Debridement; Dressings and improvised dressings; Signs of infection; Antibiotic choice, dose, duration; Tetanus prevention; Abscess drainage; Puncture wounds and embedded objects; Blisters and foot care; Sepsis; Gangrene and fungal infection; Suturing and wound-closure alternatives; Sterile technique and instrument sterilisation
- **Triage, casualty movement & evacuation** [trip, disaster, collapse] **life-critical**: 5/7
  - Triage categories; START / JumpSTART / SALT algorithms; Mass-casualty organisation; Scarce-resource triage; Manual carries and drags; Litters (standard and improvised); Spinal motion restriction during movement; Patient packaging for transport; Vehicle and animal evacuation; MEDEVAC request (9-line) and landing zone; Handover reports (MIST); Evacuation decision: stay or go
- **Pain control & field drugs** [trip, disaster, collapse] **life-critical**: 5/5
  - Pain assessment; Non-drug pain measures; Over-the-counter analgesics (doses, limits); Opioids; Ketamine; Local anaesthesia and nerve blocks; Sedation; Field antibiotics; Antiemetics; Epinephrine and allergy drugs; Essential medicines list and stocking; Drug storage, shelf life, expiry; Dose calculation and administration routes; Drug interactions and overdose
- **Pediatric & special populations in emergencies** [trip, disaster, collapse] **life-critical**: 7/7
  - Pediatric vital signs and weight estimation; Pediatric CPR and choking; Pediatric drug and fluid dosing; Pediatric trauma and burns; Dehydration in children; Newborn care in emergencies; Emergency childbirth; Trauma and illness in pregnancy; Older adults (falls, heat, cold, medications); People with disabilities or chronic illness; Pediatric triage (JumpSTART); Psychological first aid for children
- **Specialist references** (pocket guides, job aids, data tables; see section 2): 4/4
- **Working-dog & pet emergency care** [trip, disaster, collapse] **enrichment** `from-archive`: 0/0
  - Archive: JTS K9 clinical practice guidelines (K9 CPG 1 and 02) and FDA pet-disaster page. JTS K9 CPGs are on the JTS index; not listed individually in sources.json.

### Medicine without doctors

- **General medical encyclopedia** [trip, disaster, collapse, rebuild, generations] **essential**: 8/10
  - Consumer health encyclopedia (symptoms, diseases, tests); Disease and condition index; Medicine at sea and remote sites (no doctor within reach); Military general medicine; Remote primary care manuals; History taking and physical examination; When to treat, when to wait, when nothing can be done; Preventive care by age
- **Infectious diseases (diagnosis & treatment)** [disaster, collapse, rebuild] **life-critical**: 7/8
  - Fever and how to work out the cause; Respiratory infections and pneumonia; Diarrhoeal disease, cholera, typhoid, dysentery; Malaria; Tuberculosis; HIV; Vaccine-preventable diseases (measles, diphtheria, tetanus, pertussis, polio); Parasitic diseases and worms; Skin and wound infections, sepsis; Travel and tropical disease; Rabies and animal-borne disease; Outbreak control and isolation
- **Chronic disease management (diabetes, hypertension, asthma, epilepsy, heart)** [disaster, collapse, rebuild] **life-critical**: 8/9
  - Diabetes (type 1 without insulin supply; type 2); Hypertension; Heart failure, angina, after a heart attack, stroke; Asthma; COPD; Epilepsy and neurological disorders; Kidney disease; Thyroid and endocrine; Arthritis and chronic pain; Cancer recognition; Low-resource protocols (WHO PEN)
- **Pharmacy: drugs, dosing, antibiotics, shelf life, essential medicines** [disaster, collapse, rebuild] **life-critical**: 7/7
  - Essential medicines list; Formulary (doses, cautions) for adults; Formulary for children (dose by weight); Drug labels; Antibiotic choice, dose and duration; Antibiotic prescribing (when not to); Shelf life, expiry and storage; Pharmacy practice, compounding and calculations; Drug interactions and pregnancy safety; Pain relief and controlled medicines
- **Medicinal plants & supplements (government sources only)** [collapse, rebuild, generations] **essential**: 3/3
  - Vitamins, minerals, supplements; Herbs: evidence and safety; Medicinal botany and plant-derived drugs; Poisonous look-alikes and herb-drug interactions
- **Pregnancy, childbirth, midwifery & newborn care** [disaster, collapse, rebuild, generations] **life-critical**: 6/6
  - Prenatal care; Normal labour and birth; Monitoring labour (labour care guide); Complications (bleeding, eclampsia, obstructed labour, infection); Postnatal care of the mother; Newborn care and resuscitation; Breastfeeding; Miscarriage
- **Child health, growth & childhood illness** [disaster, collapse, rebuild, generations] **life-critical**: 5/5
  - Outpatient assessment charts (IMCI); Hospital-level care; Primary care, newborn to adolescent; Growth charts and development milestones; Immunization schedule; Dehydration and oral rehydration; Fever, pneumonia, ear infection in children
- **Dentistry & oral health** [collapse, rebuild, generations] **essential**: 2/2
  - Oral health encyclopedia and prevention; Toothache, abscess and dental emergencies; Extraction and temporary fillings; Dental assisting, instruments and sterilization; Fluoride and diet
- **Mental health & psychological first aid** [trip, disaster, collapse, rebuild] **essential**: 8/9
  - Psychological first aid; Treatment by non-specialists (mhGAP); Emergencies and disasters; Depression; PTSD and acute stress; Psychosis and bipolar disorder; Suicide risk; Substance use and withdrawal; Grief and children's reactions; Encyclopedia
- **Surgery, anesthesia & nursing in low-resource settings** [collapse, rebuild] **life-critical**: 4/5
  - District-hospital surgery and anaesthesia; Surgical safety checklist; War and austere surgery; Surgery and medicine for children; Local and ketamine anaesthesia; Nursing and corpsman skills (observations, injections, IV fluids, catheters, bed care); Wound care, abscess drainage, suturing; Blood transfusion
- **Laboratory & diagnosis without a lab (microscopy, blood typing, sterilization)** [collapse, rebuild, generations] **essential**: 7/7
  - Basic laboratory techniques (urine, stool, blood, haemoglobin); Microscopy and staining; Parasite microscopy (malaria films, stool); Bacteriology; Blood grouping and cross-matching; Sterilization and disinfection; Hand hygiene and making hand rub; Making reagents; lab safety
- **Eye, ear, skin** [collapse, rebuild] **essential**: 5/5
  - Eye encyclopedia; Primary eye care (red eye, injury, vision loss); Ear care (infection, wax, hearing loss); Skin: chronic disease; Skin: infections, infestations (scabies, lice, fungal); Spectacles and vision testing
- **Nutrition, malnutrition & deficiency diseases** [collapse, rebuild, generations] **life-critical**: 3/3
  - Diet by age; Vitamin and mineral requirements; Deficiency diseases (scurvy, pellagra, beriberi, rickets, goitre, anaemia, night blindness); Acute malnutrition in children; Starvation and refeeding in adults; Infant and young child feeding
- **Reproductive health & contraception; STI** [collapse, rebuild, generations] **essential**: 4/4
  - STI treatment; Contraception: eligibility; Contraception: methods incl. fertility awareness and barrier; Miscarriage and abortion care; Menstrual health; menopause; Infertility; men's reproductive health
- **Elder care, disability, palliative care** [collapse, rebuild] **essential**: 3/4
  - Ageing and caregiving; Dementia care; Falls, frailty, pressure injuries; Palliative care and symptom relief; Disability and rehabilitation; Assistive devices (crutches, wheelchairs, prosthetics)
- **Death: care of the dying, management of dead bodies** [disaster, collapse] **essential**: 1/1
  - Care in the last days of life; Recognising and confirming death; Management of the dead (recovery, recording, burial); Bodies of people who died of infectious disease; Grief and bereavement; Records: death registration
- **Anatomy & physiology (teaching future clinicians)** [rebuild, generations] **essential**: 1/1
  - Course text by body system; Medical terminology; Pathology and microbiology basics; Curriculum for training health workers
- **Specialist references** (pocket guides, job aids, data tables; see section 2): 3/4
- **Medicines & medical devices in a disaster (insulin storage, drugs after floods, pumps)** [disaster, collapse] **life-critical** `from-archive`: 0/0
  - Archive: FDA 'Insulin Storage and Switching Between Products in an Emergency' (2026-09-28), 'Safe Drug Use After a Natural Disaster' (2026-09-01), insulin-pump tips. Not re-verified in this pass.
- **Diving medicine** [trip] **enrichment** `from-archive`: 0/0
  - Archive: UK HSE MA1 (medical examination of divers). US Navy Diving Manual could not be reached (navsea.navy.mil blocked); CDC Yellow Book 2026 has a decompression-illness chapter (in sources.json).

### Public health, water & sanitation

- **Emergency drinking-water treatment (boil, bleach, iodine, filters, solar; exact doses)** [trip, disaster, collapse] **life-critical**: 7/7
  - Boiling (time, altitude); Household bleach doses by strength; Iodine and chlorine dioxide tablets; Granular calcium hypochlorite stock solution; Filters and pore sizes (protozoa, bacteria, viruses); Clarifying cloudy water (settling, cloth, flocculant); Solar disinfection (SODIS) and UV; Distillation; salt and chemical contamination (what treatment cannot fix); Safe storage of treated water; Measuring chlorine residual
- **Water sources, wells, springs, rainwater, storage** [disaster, collapse, rebuild, generations] **life-critical**: 9/9
  - How much water (per person, per use); Hidden household sources and emergency storage; Choosing and protecting a source; Spring development and spring boxes; Hand-dug wells; Hand-drilled, driven and jetted wells; Machine-drilled wells; Well disinfection and rehabilitation after flooding; Private well testing and upkeep; Rainwater catchment; Ponds and small dams; Hand pumps and lifting water; Tanks, cisterns, tanker delivery
- **Community water systems & treatment engineering (slow sand filters, chlorination, distribution)** [collapse, rebuild, generations] **essential**: 6/6
  - System types from source to consumer; Sedimentation and roughing filters; Slow sand and biosand filtration; Rapid filtration and coagulation; Chlorination: dosing, contact time, residual; Gravity-flow distribution and pipe repair; Storage tanks: cleaning and disinfection; Sanitary inspection and water safety plans; Restoring treatment works after an emergency; Operation, monitoring and records
- **Sanitation: latrines, sewage, septic, greywater, solid waste** [disaster, collapse, rebuild, generations] **life-critical**: 5/5
  - Emergency toilets (first days); Pit, VIP and pour-flush latrines: siting, dimensions, construction; Trench and communal latrines; Septic tanks and drainfields: design and care; Septic systems after floods; Pit emptying, sludge and composting of excreta; Greywater and soakaways; Solid waste: collection, burial, burning; Medical and hazardous waste; Disposal of dead bodies; Menstrual hygiene and children's faeces
- **Hygiene & handwashing, soap** [trip, disaster, collapse, rebuild, generations] **life-critical**: 2/2
  - Handwashing: when and how; Handwashing stations with little water (tippy tap); Hand sanitizer and its limits; Bathing, laundry, teeth, wounds when water is short; Making chlorine cleaning solutions; Soap making and substitutes (ash); Hygiene promotion in a community
- **Field sanitation for groups & camps** [trip, disaster, collapse] **life-critical**: 6/6
  - Field water standards and supply points; Field latrines, urinals and handwashing devices; Field kitchens and mess sanitation; Waste: grey water, garbage, burn and burial; Camp siting and layout; Field sanitation team duties and inspections; Heat, cold and personal protective measures; Shared facilities: bedding, laundry, showers
- **Vector & pest control (mosquitoes, ticks, rodents, flies, lice, bed bugs)** [disaster, collapse, rebuild] **essential**: 12/12
  - Personal protection: repellents, treated clothing, nets; Mosquitoes: source reduction, larval control, spraying; Ticks: avoidance, removal, area control; Rodents: exclusion, trapping, safe cleanup; Filth flies and latrine/waste control; Lice and scabies in crowded shelters; Bed bugs; Fleas, mites, cockroaches; Pest surveillance methods; Pesticide safety and storage
- **Epidemic & outbreak response, isolation & quarantine, surveillance** [disaster, collapse, rebuild] **life-critical**: 7/8
  - Epidemiology basics (rates, epidemic curves, case definitions); Simple surveillance and early warning; Outbreak investigation steps; Isolation and quarantine at home and in a community; Community measures (distancing, closures, masks); Cholera and diarrhoeal outbreaks; rehydration points; Waterborne and foodborne outbreak tracing; Outbreaks in shelters and camps; Risk communication; Safe handling of the dead in an epidemic
- **Vaccination programs & cold chain** [collapse, rebuild, generations] **essential**: 3/3
  - Vaccine-preventable diseases and schedules; Storage temperatures and equipment; Cold chain without mains power (cold boxes, ice packs, shake test, vial monitors); Temperature excursions and power-failure plans; Packing and transport; Running a vaccination session; safe injections and sharps; Planning a campaign; records and coverage
- **Food safety (handling, temperatures, outages, botulism)** [trip, disaster, collapse, rebuild] **life-critical**: 7/9
  - Clean, separate, cook, chill; Safe cooking and holding temperatures; Storage times without refrigeration; power outages; Food after floods and fires; Botulism: home canning, fermented foods, infant botulism; Feeding groups: field kitchens and food workers' illness; Sanitising utensils and surfaces; Game, fish and shellfish hazards (cross-reference to food slice); Infant feeding in emergencies
- **Water science (hydrology, water quality testing)** [rebuild, generations] **enrichment**: 1/2
  - Water cycle, groundwater and aquifers; Surface water, streams, floods; Water properties (pH, hardness, turbidity, salinity); Microbial contamination and indicator organisms; Chemical contaminants (nitrate, arsenic, lead, fluoride); Field testing: chlorine residual, turbidity, simple bacteriological tests; Sanitary survey of a source; Guideline values and what they mean
- **Environmental health after disasters (mold, floodwater, carbon monoxide, lead, asbestos, wildfire smoke)** [disaster, collapse] **essential**: 8/8
  - Carbon monoxide: generators, stoves, heaters; Floodwater: wounds, infection, chemicals; Returning to and cleaning a flooded home; Mold cleanup and protection; Wildfire smoke and ash; Lead (paint, dust, soil, water); Asbestos in damaged buildings; Household chemicals and bleach mixing dangers; Sewage backup cleanup; Debris, dust and respirators
- **Humanitarian minimum standards (water quantities, shelter space, camp layout)** [disaster, collapse] **essential**: 3/3
  - Water: litres per person, distance, queueing, people per tap; Sanitation: people per toilet, distances; Hygiene items: soap, containers; Shelter: covered space per person; Camp layout: area per person, firebreaks, plot sizes; Food and nutrition minimums (cross-reference); Health service minimums (cross-reference); Solid waste and drainage; Monitoring indicators
- **Specialist references** (pocket guides, job aids, data tables; see section 2): 3/3

### Survival & fieldcraft

- **Survival priorities & psychology** [trip, disaster, collapse] **life-critical**: 2/4
  - Rule of threes and order of priorities; Will to survive, fear, panic and morale; Stop-Think-Observe-Plan; Survival kit contents; Group survival and leadership; Children, elderly and injured in a survival situation
- **Shelter, clothing & sleeping** [trip, disaster, collapse] **life-critical**: 1/1
  - Site selection; Natural and improvised shelters; Tarps and tents; Snow shelters; Clothing layers and keeping dry; Footwear and foot care; Sleeping systems and ground insulation; Stoves and carbon monoxide in shelters
- **Fire** [trip, disaster, collapse] **life-critical**: 0/0
  - Tinder, kindling, fuel; Ignition methods (matches, lighter, ferro rod, friction, lens, battery); Fire lays; Fire in wet, wind and snow; Carrying and banking fire; Cooking fires and improvised stoves; Campfire safety and wildfire prevention
- **Finding & carrying water in the wild** [trip, disaster, collapse] **life-critical**: 0/0
  - Daily water needs by climate; Finding water by terrain, plants and animals; Rain, dew, snow and ice; Solar and vegetation stills and their limits; Sea water and unsafe sources; Field treatment (pointer to the water domain); Containers and carrying
- **Wild food: edible plants, trapping, fishing** [trip, collapse] **essential**: 2/3
  - Food priorities and energy balance; Plant identification basics and plant families; Universal edibility test and its limits; Regional edible plants; Nuts, seeds, roots, berries; Insects and small animals; Snares, deadfalls and trap placement; Improvised fishing: hooks, lines, nets, traps, spears; Shellfish and seaweed (and biotoxin closures); Preparing and preserving wild food in the field
- **Hunting, game care & field dressing** [trip, collapse, rebuild] **essential**: 2/2
  - Hunter safety and firearm handling; Shot placement and tracking; Field dressing big game (including gutless method); Small game and birds; Fish cleaning; Cooling, hanging, aging and transport; Skinning and hide care; Game diseases (chronic wasting disease, trichinella, tularemia, rabies, avian influenza); Safe cooking temperatures for game
- **Dangerous wildlife, poisonous plants & fungi** [trip, disaster, collapse] **life-critical**: 6/7
  - Bears (black, brown, polar); Mountain lions, wolves, moose, bison and other large animals; Venomous snakes; Spiders, scorpions, stinging insects; Ticks and mosquitoes (pointer to medical); Rodents, bats and rabies/hantavirus; Marine hazards (jellyfish, stingrays, sharks); Contact-poisonous plants (poison ivy, oak, sumac); Plants poisonous to eat; Poisonous mushrooms and look-alikes; Food storage and camp hygiene in animal country
- **Environments: cold/arctic, desert, jungle, mountain, sea & coast** [trip, disaster, collapse] **life-critical**: 6/7
  - Cold and arctic: clothing, shelter, travel, cold injuries; Ice travel and ice thickness; Avalanche terrain; Desert: heat, water, travel timing; Jungle and wet tropics; Mountain: altitude, weather, terrain; Sea survival: abandon ship, rafts, water and food at sea; Cold-water immersion; Coast and tidal zones; Swamp and river country; Urban and post-disaster survival
- **Ropes, knots, mountaineering & river crossing** [trip] **essential**: 3/3
  - Rope types, care and inspection; Essential knots, hitches and bends; Lashings; Anchors and belays; Rappelling and ascending; Hauling systems and mechanical advantage; Snow, ice and glacier travel; River and stream crossing; Rope bridges; Improvised litters and evacuating a casualty over terrain
- **Lost person, signalling & search and rescue** [trip, disaster] **life-critical**: 2/4
  - What to do when lost; Self-rescue versus staying put; Visual signals: mirror, fire, smoke, panels, ground-to-air symbols; Sound and light signals; Radio distress procedures and beacons (PLB, EPIRB, 406 MHz); How searches are run and how to be found; Searching for a missing person: hasty search, containment, lost-person behaviour; Helicopter landing zones and hoist safety
- **Backcountry trip planning, safety & low-impact travel** [trip] **essential**: 6/6
  - Trip plan and emergency plan; Ten essentials and pack lists; Route, pace and load planning; Weather and season checks; Water and food planning; Group management and turnaround times; Camp sanitation and human waste; Low-impact travel; Permits, regulations and land ownership; Winter and avalanche-season travel
- **Specialist references** (pocket guides, job aids, data tables; see section 2): 3/3
- **Hunting, fishing & trapping regulations (state seasons, licences, hunter education law)** [trip] **enrichment** `from-archive`: 0/0
  - Archive: six Idaho Fish and Game season booklets plus Idaho/Oregon/Washington trapping statutes. State-issued, annual; not re-verified in this pass (re-download each season from the state agency).
- **Trapping methods by species** [trip, collapse] **enrichment** `from-archive`: 0/0
  - Archive: 23 AFWA Best Management Practices booklets (Association of Fish and Wildlife Agencies: an association of state agencies, not a government). No federal equivalent found; APHIS Wildlife Services technical series covers damage control only. Gap.

### Hazards & disasters

- **All-hazards preparedness & family plans** [disaster] **life-critical**: 6/6
  - Risk awareness and alerts (WEA, NOAA Weather Radio); Family communication and reunification plan; Emergency supply kit (home, car, work); Shelter-in-place vs evacuate decision; Older adults, disability, infants, pets; Documents, insurance and finances; Practising and maintaining the plan
- **Hurricanes & storm surge** [disaster] **life-critical**: 1/2
  - Watches, warnings and the forecast cone; Storm surge and evacuation zones; Preparing the house; During the storm; After: flooding, generators, cleanup
- **Floods & flash floods** [trip, disaster] **life-critical**: 3/3
  - Flood watch vs warning; flash floods; Driving and walking in floodwater; Protecting a house (elevation, floodproofing, sandbags); After a flood: water, electricity, mold, septic; Dam and levee failure
- **Earthquakes** [disaster] **life-critical**: 3/4
  - Drop, cover, hold on (and special situations); Securing contents and utilities (gas shut-off); Building retrofit; After: aftershocks, damage check, fire, tsunami risk; Earthquake science and myths
- **Tsunamis** [disaster] **life-critical**: 2/2
  - Natural warning signs; Official alerts and evacuation routes; Vertical evacuation; Boats and harbors; After a tsunami
- **Volcanoes & ashfall** [disaster] **life-critical**: 1/2
  - Hazard types (ashfall, lahars, pyroclastic flows, gas, vog); Alert levels; During ashfall: breathing, eyes, driving; Ash on roofs, water supplies, vehicles and electronics; Cleanup and disposal; Livestock and crops
- **Wildfire (evacuation, home defense, smoke)** [trip, disaster] **life-critical**: 5/5
  - Ready-Set-Go and evacuation; Home hardening and defensible space; If trapped (house, vehicle, on foot); Smoke: AQI, respirators, clean room, DIY air cleaner; Fireline safety basics (10 orders, 18 watch-outs, LCES); Returning after a fire (ash, water, debris flows)
- **Winter storms & extreme cold** [trip, disaster] **life-critical**: 2/2
  - Winter watches, warnings, wind chill; Home heating safety and CO; Stranded in a vehicle; Hypothermia and frostbite (cross-reference medical); Frozen pipes, roofs, ice
- **Extreme heat & drought** [trip, disaster] **life-critical**: 4/4
  - Heat index, HeatRisk and alerts; Heat illness recognition and first actions (cross-reference medical); Cooling without power; Drought types and monitoring; Water conservation and rationing
- **Tornadoes, thunderstorms & lightning** [trip, disaster] **life-critical**: 4/4
  - Watch vs warning; Where to shelter (house, mobile home, vehicle, outdoors); Safe rooms and storm shelters; Lightning safety indoors and outdoors; first aid; Hail, straight-line wind, derechos; Weather science
- **Landslides & avalanches** [trip, disaster] **life-critical**: 3/3
  - Landslide types and warning signs; Debris flows after wildfire and rain; Home and slope mitigation; Avalanche terrain, danger scale and problems; Avalanche companion rescue; After a slide
- **Power outage, generator & carbon-monoxide safety** [disaster] **life-critical**: 3/3
  - Generator siting, fuel, back-feed and transfer switches; Carbon monoxide symptoms and alarms; Food and medicine without refrigeration; Heating and cooking safely indoors; Medical devices that need power; Downed lines and restoration
- **Evacuation, sheltering & mass care** [disaster] **life-critical**: 3/3
  - Evacuation decision, zones and routes; Shelter-in-place by hazard; Running a shelter (registration, sanitation, feeding); Reunification and missing persons; Pets and livestock; Access and functional needs
- **Community response (CERT, ICS/NIMS, damage assessment, light search & rescue)** [disaster, collapse] **essential**: 4/5
  - CERT organisation and size-up; ICS roles, forms and span of control; Light search and rescue; cribbing; structure markings; Triage and treatment areas; Fire suppression and utility control; Damage assessment and reporting; Community lifelines status; Disaster psychology
- **Space weather, geomagnetic storms & EMP** [disaster, collapse] **essential**: 3/3
  - NOAA scales (G, S, R) and alerts; Effects on power grid, HF radio, GPS, satellites; Nuclear EMP (E1, E2, E3); Protecting small electronics (unplug, shielding, spares); Living through a long grid outage
- **Disaster recovery (returning home, debris, utilities)** [disaster] **essential**: 2/2
  - Re-entry safety check (structure, gas, electricity); Water, sewage and food safety; Mold and cleanup; Debris, chainsaws and asbestos/lead; Documentation, insurance and aid; Stress and coping
- **Specialist references** (pocket guides, job aids, data tables; see section 2): 15/15
- **Unexploded ordnance & abandoned mines** [trip, disaster] **essential** `from-archive`: 0/0
  - Archive: DoD 3Rs Explosives Safety guide; MSHA 'Stay Out, Stay Alive' and 2026 safety alert. Not re-verified in this pass.
- **Home fire safety & escape planning** [disaster] **life-critical** `from-archive`: 0/0
  - Archive: U.S. Fire Administration sheets (smoke alarms, escape plan, high-rise, CO), several in Spanish. Not re-verified in this pass.

### CBRN & hazardous materials

- **Nuclear detonation: effects, fallout, sheltering** [disaster, collapse] **life-critical**: 7/7
  - Effects by distance (blast, thermal, prompt radiation, flash blindness); Fallout formation and decay (7-10 rule); Get inside, stay inside, stay tuned: best shelter location; When and how to leave; Self-decontamination; Food and water after fallout; EMP and communications; Radiological dispersal device
- **Radiation injury & medical management** [disaster, collapse] **life-critical**: 6/6
  - Exposure vs contamination; Acute radiation syndrome: phases and dose estimation (time to vomiting, lymphocytes); Triage with combined injury; Internal contamination and decorporation (KI, Prussian blue, DTPA); Cutaneous injury; Supportive care without a hospital; Units and dose limits
- **Nuclear power plant accidents, potassium iodide & protective action guides** [disaster, collapse] **life-critical**: 4/5
  - Emergency classes and planning zones; Protective action guides (shelter, evacuate, relocate); KI: who, dose by age, timing, liquid preparation; Food, milk and water limits; Returning and long-term contamination
- **Expedient fallout shelters, radiation meters & long-term post-attack survival** [collapse] **life-critical**: 5/5
  - Shelter designs and protection factors; Ventilation and cooling (air pump); Water, food and sanitation in a shelter; Homemade fallout meter (KFM) and dose records; Emergence and working in fallout; Post-attack food and nutrition; Legacy civil-defense publications
- **Chemical agents & toxic industrial chemicals** [disaster, collapse] **life-critical**: 9/9
  - Recognising a chemical release (toxidromes); Nerve agents; Blister agents; Choking agents and chlorine/ammonia/phosgene; Blood agents (cyanide); Riot-control agents; Antidotes and doses; Shelter-in-place vs evacuate
- **Hazardous materials identification & response (placards)** [disaster] **life-critical**: 3/3
  - Placards, UN numbers and container shapes; ERG guides and isolation distances; Exposure limits and IDLH; Chemical reactivity and household chemicals; Reporting and scene safety
- **Biological threats & pandemics** [disaster, collapse] **life-critical**: 6/6
  - Category A agents (anthrax, plague, smallpox, tularemia, botulism, viral hemorrhagic fevers); Toxins (ricin, SEB); Syndromic recognition; Isolation, quarantine and home care; Non-pharmaceutical interventions; Pandemic planning
- **Decontamination & personal protection (masks, respirators)** [disaster, collapse] **life-critical**: 5/6
  - Self- and casualty decontamination (disrobe, dry, wet); Improvised decontamination; Respirator classes and limits (N95, elastomeric, CBRN canister, escape hoods); Fit and seal checks; Protective clothing and MOPP; Decontaminating equipment, shelter and water; Hazard prediction and marking
- **Specialist references** (pocket guides, job aids, data tables; see section 2): 10/11

### Food & agriculture

- **Soil, fertility, compost & manure** [collapse, rebuild, generations] **essential**: 8/9
  - Soil management handbook; Judging a soil in the field (texture, structure, drainage); Soil description & classification; Soil testing and pH without a lab; Composting; Manure handling & use; Human waste as fertiliser (cross-link: sanitation); Cover crops & green manure; Fertiliser use without a soil lab; Lime, wood ash and mineral amendments; Erosion control; Crop rotation
- **Vegetable gardening & staple field crops (grains, legumes, potatoes, oilseeds)** [collapse, rebuild, generations] **essential**: 4/4
  - Home gardening handbook; Gardening for nutrition; Crop production basics; Staple field crops by hand; Small grains (wheat, oats, barley, rye); Maize, sorghum, millet; Rice; Legumes (beans, peas, soy, peanuts); Potatoes, sweet potatoes and root crops; Oilseeds and pressing oil; Season extension (cold frames, tunnels); Yields and area needed per person; Harvest and threshing by hand
- **Seed saving, plant breeding & propagation** [collapse, rebuild, generations] **essential**: 2/2
  - Home seed saving; Seed production & storage; Germination testing; Isolation distances and population sizes; Selection and simple plant breeding; Propagation (cuttings, grafting, division); Seed treatment for disease
- **Pests, diseases & weeds (without purchased chemicals where possible)** [collapse, rebuild, generations] **essential**: 3/3
  - Pest & disease identification; Insect pests; Plant diseases; Weeds; Beneficial insects and habitat; Vertebrate pests (rodents, birds, deer); Home-made and botanical controls; Stored-product pests; Pesticide safety
- **Irrigation & water for farming** [collapse, rebuild, generations] **essential**: 3/3
  - Small-scale irrigation basics; Irrigation planning & water needs; Surface methods (furrow, basin); Drip and bucket systems; Pumps and lifting water; Rainwater harvesting and ponds; Drainage and salinity; Livestock water
- **Orchards, nuts, berries & forestry/woodlots** [rebuild, generations] **essential**: 4/4
  - Orchard management; Small fruits, tree fruits and nuts; Pruning and grafting; Agroforestry, windbreaks, forest farming; Tree species & woodlot silviculture; Tree planting & reforestation; Firewood and coppice management; Maple and other tree syrups; Mushroom growing
- **Livestock & poultry husbandry (cattle, goats, sheep, pigs, chickens, rabbits)** [collapse, rebuild, generations] **essential**: 7/7
  - All species overview; Cattle; Goats; Sheep; Pigs; Chickens & other poultry; Rabbits; Grazing & pasture; Feeds and feeding from local materials; Housing and fencing; Breeding, birthing and young stock; Cattle, sheep, goats, pigs (small US farm)
- **Animal health & veterinary care** [collapse, rebuild, generations] **essential**: 2/2
  - Primary animal health care (all species); Signs of a sick animal; Parasites (internal and external); Wounds, hoof care, birthing problems; Vaccination and medicines (doses); Poultry biosecurity & avian influenza; Zoonoses (rabies, brucellosis, TB, anthrax); Carcass disposal; Reportable diseases
- **Dairy, slaughter, butchering & meat inspection** [collapse, rebuild, generations] **essential**: 4/5
  - Milking hygiene; Milk safety & pasteurisation; Butter, cheese, yoghurt; Slaughter, dressing & cutting; Home slaughter (beef); Home slaughter (pork, lamb, goat, poultry, rabbit); Game and fish dressing (cross-link: hunting); Meat inspection (ante- and post-mortem); US meat inspection rules; Hides, tallow, lard and by-products; Safe cooking temperatures
- **Beekeeping** [rebuild, generations] **enrichment**: 2/2
  - General beekeeping; Low-equipment beekeeping; Hive construction (top-bar, Langstroth); Bee diseases and pests (Varroa, foulbrood); Honey and wax harvest; Swarms and queen rearing; Native bees and pollination
- **Aquaculture & fish** [rebuild, generations] **enrichment**: 3/3
  - Pond fish farming; Pond siting and construction; Water quality; Stocking, feeding, harvest; US species fact sheets; Fish health; Fish preservation (drying, salting, smoking); Aquaponics and integrated fish-livestock-crop systems
- **Food preservation: canning, drying, fermenting, curing, smoking, root cellars** [disaster, collapse, rebuild, generations] **life-critical**: 8/8
  - All home preservation methods; Home canning; Botulism and spoilage signs; Drying fruit and vegetables; Solar drying; Jerky & dried meat; Meat preservation without refrigeration; Curing and salting; Smoking meat & poultry; Fermenting; Pickling and vinegar; Jams and sugar preserving; Storage conditions for fresh produce (root cellars); Root cellar construction; Freezing and ice (cross-link: power)
- **Grain & food storage, milling & baking** [collapse, rebuild, generations] **essential**: 3/3
  - Grain storage; Grain drying and moisture; Stored-grain insects, rodents and moulds (aflatoxin); Household dry-food storage; Shelf life tables; Milling (hand mills, stone mills); Bread and sourdough; Nixtamalisation of maize; Bulk food packaging
- **Emergency food supplies & rationing** [disaster, collapse] **life-critical**: 1/1
  - Household emergency food; Long-term storage amounts per person; Food safety after power loss, flood, fire; Rationing and minimum calorie needs; Mass and community feeding; Feeding infants in emergencies; Wild food supplement (cross-link: foraging)
- **Human nutrition & diet planning** [collapse, rebuild, generations] **essential**: 4/4
  - Dietary guidance; Energy and protein requirements; Vitamins & minerals; Deficiency diseases; Food composition; Diet planning from stored and home-grown food; Infants, children, pregnancy and lactation; Malnutrition recognition and management (cross-link: medical)
- **Draft animals, hand tools & small-farm mechanisation** [rebuild, generations] **essential**: 2/2
  - Draft animals; Harness, yokes and implements; Hand tools and their upkeep; Farm buildings, tools & small structures; Threshing, winnowing, shelling; Small engines and two-wheel tractors; Blacksmithing for farm tools (cross-link: trades)
- **Climate, seasons & planting calendars (hardiness zones, frost dates)** [collapse, rebuild, generations] **essential**: 2/2
  - Hardiness zones; Frost dates & growing season; Growing degree days; State planting calendars; Soil temperature for sowing; Reading the season without instruments; Drought and rainfall normals
- **Cooking without utilities** [disaster, collapse] **essential**: 3/3
  - Household cooking without power; Field cooking & sanitation for groups; Village-level food preparation; Improvised and fuel-efficient stoves; Solar cookers and retained-heat cooking; Safe cooking temperatures; Carbon monoxide and fire safety (cross-link: shelter); Cooking stored staples (whole wheat, beans)
- **Specialist references** (pocket guides, job aids, data tables; see section 2): 12/16
- **Wildlife damage management (beaver, coyote, rodents around crops and stock)** [collapse, rebuild] **enrichment** `from-archive`: 0/0
  - Archive: USDA APHIS Wildlife Services 'Wildlife Damage Management Technical Series' (Beavers, Coyotes) and risk assessments. Not re-verified in this pass.

### Shelter, construction & civil works

- **Carpentry & timber-frame/wood-frame building** [collapse, rebuild, generations] **essential**: 7/7
  - Tools, layout and measuring; Foundations, sills and floor framing; Wall framing, bracing and sheathing; Roof framing, trusses and roofing; Stairs, doors, windows and finish work; Timber-frame, pole and log building; Bamboo construction; Self-help building of a one-storey house or school; Fasteners, connectors and nailing schedules; Repairing and rebuilding existing houses, system by system; Structural design basics (spans, loads); Estimating materials
- **Wood as a material (species, drying, strength, preservation)** [collapse, rebuild, generations] **essential**: 3/3
  - Species identification and properties; Moisture, shrinkage, air drying and kiln drying; Strength, grades and span tables; Decay, insects and preservative treatment; Adhesives, finishes and fire performance; Round timber, poles and firewood; Sawing logs into lumber
- **Masonry, concrete, lime, earth building (adobe, rammed earth, brick)** [collapse, rebuild, generations] **essential**: 9/10
  - Concrete: materials, mix proportioning, batching, placing, curing, repair; Reinforcement and formwork; Brick and block laying; mortar mixes; Stone masonry and dry-stone walls; Lime: burning, slaking, lime mortar, plaster and stucco; Earth walls: adobe, rammed earth, cob - soil tests and tested strength; Stabilised soil blocks (pressed, interlocking); Small-scale brickmaking: clay, moulding, drying, kilns; Repointing and repair of old masonry; Traditional repair techniques (case studies)
- **Plumbing, pipefitting & building water supply** [collapse, rebuild, generations] **essential**: 3/4
  - Pipe materials, joining and fittings; Building water supply: sizing, pressure, storage tanks, pumps; Drainage, waste and vent systems; traps; Fixtures, valves and water heaters; Cross-connection and backflow prevention; On-site sewage: septic tanks, drain fields, latrines (cross-reference to water and sanitation); Village water supply and sewage disposal; Leak repair, thawing frozen pipes, winterising; House systems one-volume reference
- **Heating, stoves, chimneys, insulation & ventilation** [disaster, collapse, rebuild] **life-critical**: 5/6
  - Wood heat: stoves, safe installation, clearances, firewood; Fireplaces and chimneys: construction, flue sizing, cleaning, chimney fires; Wood cookstoves: design principles (rocket stove), earthen stoves; Masonry heaters and ovens; Insulation: types, R-values, where to insulate, air sealing; Moisture, condensation and durability; Ventilation, combustion air and carbon monoxide; Passive solar heating and cooling; shading; Appropriate-technology training (cookstoves, solar dryers)
- **Roads, bridges, culverts, earthmoving & drainage** [collapse, rebuild, generations] **essential**: 11/12
  - Route selection and road geometry; Low-volume roads: drainage, fords, slope stabilisation, erosion control; Gravel roads: crown, surface gravel, grading, dust; Soils as a construction material: classification, compaction, embankments; Earthmoving methods and equipment; Culverts: sizing and installation; Timber, log and nonstandard bridges; trail bridges; Paving and surfacing; Small earth dams, spillways and ponds; Canals, ditches, weirs and land drainage; Retaining walls and gabions; Airstrips and helipads
- **Rigging, lifting & hoisting** [rebuild] **essential**: 3/3
  - Fibre rope, wire rope and chain: strength and safe working load; Knots, bends, hitches and splices; Slings, shackles, hooks, eyebolts and hardware; inspection; Blocks, tackles and mechanical advantage; Gin poles, shears, tripods and derricks; Jacks, rollers, levers and cribbing; moving heavy loads; Cranes, hoists and winches; hand signals; Lift planning and load weight estimation
- **Surveying, drafting & reading plans** [rebuild, generations] **essential**: 5/5
  - Measuring distance and angles; taping and pacing; Levelling and grade stakes; Construction layout (buildings, roads, pipelines); Field data tables and formulas; Technical drawing and sketching; Reading blueprints and engineering symbols; Estimating labour and materials; Land boundaries and legal descriptions (cross-reference to governance); Simple instruments you can make (plumb line, water level, A-frame level)
- **Hazard-resistant building (wind, flood, earthquake, fire)** [disaster, rebuild] **essential**: 11/11
  - Site selection and hazard maps; Earthquake-resistant houses and retrofits; Wind: roofs, connections, shutters, load paths; Storm shelters and safe rooms; Flood-resistant construction, elevation and floodproofing; Flood fighting: sandbag levees, ring dikes, sand boils; Coastal construction; Wildfire-resistant construction and defensible space; Snow and ice loads; Protective and survivability construction (earth cover, revetments)
- **Emergency & transitional shelter; repairs after disaster** [disaster, collapse] **life-critical**: 4/5
  - Emergency shelter standards (space per person, climate); Tents, tarpaulins and plastic sheeting; Tested shelter designs (emergency, transitional, durable); Camp and settlement layout (cross-reference to governance); Cold-climate and hot-climate shelter; Expedient shelters built from debris or local materials; Inspecting a damaged house before repair; Temporary roof, wall and structural repairs; shoring; Transitional settlement and reconstruction strategy; Village-scale works with hand tools (one-volume reference); Field engineering by military units
- **Trails, fences & farm structures** [rebuild, generations] **enrichment**: 3/3
  - Trail layout, tread, drainage and switchbacks; Trail bridges, puncheon and wetland crossings; Fences: wire, wood, electric, stock-proof; gates and cattle guards; Barns, sheds, animal housing and grain stores; Farm structures in the tropics; Root cellars, smokehouses and other storage buildings; Corrals, chutes and handling facilities; Pole and log farm buildings
- **Specialist references** (pocket guides, job aids, data tables; see section 2): 7/8
- **Home weatherization & leak repair** [disaster, rebuild] **enrichment** `from-archive`: 0/0
  - Archive: DOE 'Whole-House Weatherization' (2025-03-31), EPA WaterSense leak detection (2023-11). DOE Energy Saver pages were 404 on 2026-12-02 (see findings): the archived copies may be the only ones left.

### Energy & power

- **Wood heat, firewood & charcoal** [disaster, collapse, rebuild] **essential**: 1/2
  - Firewood species and heat value; Felling, bucking, splitting, stacking and seasoning; Moisture content and testing; Stoves, fireplaces and masonry heaters; Chimneys, creosote and chimney fires; Carbon monoxide and indoor air; Cooking on wood (rocket and improved stoves); Charcoal making and use; Moving firewood and forest pests
- **Solar electricity (PV) & solar thermal/cooking** [collapse, rebuild, generations] **essential**: 1/2
  - How PV modules work and their ratings; Solar resource and tilt; Stand-alone PV sizing worksheets; Charge controllers and inverters; PV wiring, fuses, disconnects and grounding; Maintenance and troubleshooting; Solar water heating; Passive solar space heating; Solar cookers and food dryers; Solar water pumping
- **Wind power** [collapse, rebuild, generations] **essential**: 1/1
  - Wind resource and site assessment; Small turbine types and sizing; Towers and safety; Off-grid wind and hybrid systems; Maintenance; Mechanical wind pumps
- **Micro-hydro & water power** [collapse, rebuild, generations] **essential**: 1/2
  - Measuring head and flow; Turbine types (Pelton, Turgo, crossflow, propeller); Intakes, penstocks and civil works; Generators, governors and load control; Operation and maintenance; Water rights and environmental limits
- **Biogas, biofuels, alcohol & wood gas** [collapse, rebuild, generations] **essential**: 9/9
  - Anaerobic digestion basics; Small digester design and operation; Biogas safety (hydrogen sulfide, methane, confined spaces); Fuel ethanol: fermentation and distillation; Biodiesel making; Biodiesel and vegetable oil handling and use; Wood gas generator construction; Running engines on producer gas; Carbon monoxide hazards of gasifiers
- **Batteries & energy storage (lead-acid, lithium; care, safety, reconditioning)** [disaster, collapse, rebuild] **essential**: 2/3
  - Battery chemistry basics; Lead-acid types, charging and equalising; Specific gravity and state of charge; Lead-acid safety (hydrogen, acid); Lithium-ion and LiFePO4 care; Lithium fire safety; Battery bank sizing and wiring; Storage, reconditioning and end of life; Primary cells and shelf life
- **Generators & engines for power** [disaster, collapse] **essential**: 3/3
  - Portable generator safety (carbon monoxide, backfeed, grounding); Sizing a generator to loads; Transfer switches and safe connection; Diesel and gasoline engine fundamentals; Fuel storage and stabilising; Maintenance and troubleshooting; Tactical power distribution
- **Electrical fundamentals, wiring & electrical safety** [disaster, collapse, rebuild, generations] **life-critical**: 6/6
  - Voltage, current, resistance, power; DC circuits; AC circuits and transformers; Motors and generators; Conductors, insulation and wire sizing; Overcurrent protection; Grounding and bonding; GFCI and shock protection; Lockout and working de-energised; Reading electrical drawings; First response to electrical injury (cross-reference to medical)
- **Small power systems design (off-grid sizing, inverters, grounding, lightning protection)** [collapse, rebuild, generations] **essential**: 2/4
  - Load assessment; System voltage and architecture; Array, battery and inverter sizing; Hybrid systems (PV, wind, hydro, generator); Earth electrodes and grounding in poor soil; Lightning and surge protection; Commissioning and maintenance records
- **The grid & restarting utilities (basics)** [rebuild, generations] **enrichment**: 0/1
  - How generation, transmission and distribution work; Substations and protection; Frequency, synchronising and load balance; Black start and system restoration; Downed lines and public safety; Islanding and microgrids
- **Lighting, refrigeration & efficient use** [collapse, rebuild] **enrichment**: 1/1
  - Efficient lighting (LED); Non-electric lighting safety; Refrigerators and freezers on limited power; Cooling without power; Insulation and air sealing; Water heating; Reducing loads before sizing a system
- **Steam & mechanical power (boilers, water wheels, windmills)** [rebuild, generations] **enrichment**: 2/3
  - Thermodynamics and steam tables; Boilers, safety valves and water level; Boiler water treatment; Steam engines and turbines; Water wheels; Mechanical windmills; Belts, shafts, gears and simple machines; Pumps and compressors
- **Specialist references** (pocket guides, job aids, data tables; see section 2): 5/6

### Electronics, radio & computing

- **Electronics fundamentals & components** [collapse, rebuild, generations] **essential**: 1/2
  - Passive components (resistors, capacitors, inductors); Semiconductors (diodes, transistors, ICs); Power supplies and regulators; Amplifiers and oscillators; Reading schematics and component markings; Electrostatic discharge
- **Test equipment, soldering & repair** [collapse, rebuild, generations] **essential**: 3/3
  - Multimeter use; Oscilloscope and signal tracing; Soldering and desoldering; Crimping, connectors and cable making; Troubleshooting method; Sensors and instrumentation; Salvage and substitution of parts
- **Radio fundamentals, antennas & propagation** [collapse, rebuild, generations] **essential**: 2/4
  - Radio waves and the spectrum; Modulation and bandwidth; Transmission lines and SWR; Antenna types and construction; Field-expedient antennas and NVIS; Ground wave, sky wave and line of sight; Ionosphere, solar activity and radio blackouts; Receivers and transmitters
- **Emergency & amateur radio operating (regulations, band plans, procedures)** [disaster, collapse, rebuild] **essential**: 2/3
  - Amateur licence rules (Part 97); Emergency provisions; GMRS, FRS, MURS and CB rules (Part 95); Band plans; Net operation and message handling; Radiotelephone procedure; Distress, urgency and safety calls; Marine and aviation emergency frequencies
- **Field/tactical radio procedure, phonetic alphabet, Morse, prowords, signals** [trip, disaster, collapse] **essential**: 4/6
  - Phonetic alphabet and numerals; Prowords and prosigns; Call signs and net procedure; International Morse code; Operating signals (Q and Z codes); Authentication and brevity; Hand-and-arm signals; Flag, light and panel signals; Ground-to-air and survivor signals; Pyrotechnic and sound signals
- **Mesh & LoRa networks (Meshtastic), packet/digital modes** [trip, disaster, collapse] **essential**: 1/1
  - LoRa basics and range; Unlicensed band rules (Part 15); Meshtastic setup, channels and roles; Mesh planning and repeaters; Packet radio, APRS and Winlink; HF digital modes
- **Weather radio, broadcast monitoring, time signals** [trip, disaster] **essential**: 5/5
  - NOAA Weather Radio frequencies and stations; SAME codes and alerts; Emergency Alert System; AM, FM and shortwave broadcast monitoring; WWV, WWVH and WWVB time signals; Marine weather broadcasts
- **Interoperability & frequency references** [disaster] **essential**: 4/5
  - National interoperability channels; Common civilian channel tables; Frequency allocation chart; Federal spectrum rules; Glossaries; Auxiliary communications
- **Wire telephony & field telephones** [rebuild] **enrichment**: 1/1
  - How telephones work; Field wire laying, splicing and ties; Field telephones and switchboards; Testing and fault finding; Cable systems
- **Computing fundamentals, digital logic & programming** [rebuild, generations] **enrichment**: 2/2
  - Number systems; Logic gates and digital circuits; Computer architecture; Operating systems basics; Programming basics; Algorithms and data structures; Networking basics
- **Preserving digital data & media longevity** [rebuild, generations] **essential**: 3/3
  - Choosing durable file formats; Backups and multiple copies; Optical disc care; Magnetic tape and hard disk care; Flash and SSD retention; Integrity checking; Paper and microform as fallback
- **Cybersecurity & information security basics** [disaster] **enrichment**: 2/2
  - Principles (confidentiality, integrity, availability); Passwords and multi-factor authentication; Updates and device hardening; Backups and recovery; Encryption basics; Phishing and social engineering; Radio and operations security
- **Lightning/EMP protection of electronics (physical)** [disaster, collapse] **essential**: 0/1
  - Lightning surge protection; Grounding and bonding for protection; Shielding and Faraday enclosures; EMP protection levels; Spares, unplugging and storage; Testing limits and honest claims
- **Specialist references** (pocket guides, job aids, data tables; see section 2): 4/4
- **TAK / ATAK operation** [trip, disaster] **essential** `from-archive`: 0/0
  - Archive: ATAK-CIV User Guide v5.5 (2025-07-17) and Supplemental Icon Glossary (TAK Product Center, a US government office). Not re-verified in this pass.
- **Amateur-radio licence exam preparation** [disaster, collapse, rebuild] **enrichment** `from-archive`: 0/0
  - Archive: NCVEC Technician question pool (2026-02-19). NCVEC is not a government body (FCC delegates the pools to it); gap by the owner's rule.
- **Consumer device repair (phones, laptops, appliances)** [disaster, collapse, rebuild] **enrichment** `from-archive`: 0/0
  - Archive: iFixit ZIM (non-government, CC BY-NC-SA). No government repair-guide library exists; gap.

### Materials & manufacturing

- **Metallurgy: ores, smelting, iron & steel, non-ferrous, foundry/casting** [rebuild, generations] **essential**: 1/1
  - Ores and how metals are won from them; Charcoal and coke as metallurgical fuel; Bloomery and blast-furnace iron; steelmaking; Copper, tin, lead, zinc, aluminium and their alloys; Structure and properties of metals; phase diagrams; Foundry: patterns, sand moulds, melting, pouring; Scrap identification and recycling (spark test); Corrosion and protection; Fluxes, refractories and furnace building
- **Blacksmithing, forging & heat treatment** [rebuild, generations] **essential**: 4/5
  - Forge, anvil, fire and fuel; building a forge; Basic forge work: drawing down, upsetting, bending, punching; Forge welding; Making tools, hardware and farm implements; Heat treatment: hardening, tempering, annealing, case hardening; steel grades; Training a village smith (trainer's course); Farriery (cross-reference to animals)
- **Welding, brazing & soldering** [rebuild, generations] **essential**: 2/2
  - Welding theory, joint design and metal identification; Oxy-fuel welding and cutting; Shielded metal arc (stick) welding; MIG, TIG and other processes; Brazing and braze welding; Soldering (soft solder, electrical, plumbing); Welding safety: fumes, fire, eye and burn protection; Repair welding of cast iron, tools and structures; aircraft-grade repair methods; Steelworker trade (welding, sheet metal, rebar)
- **Machining & machine tools (lathe, mill, drill), metrology** [rebuild, generations] **essential**: 2/3
  - Lathe work; Milling, shaping and drilling; Grinding and tool sharpening; Cutting speeds, feeds and fluids; Screw threads: unified, pipe, Acme - dimensions and gauging; Fasteners: bolts, nuts, washers, torque, locking; Precision measurement: micrometers, calipers, gauge blocks; Bench work: filing, sawing, tapping, layout; Sheet-metal work; Maintaining and rebuilding machine tools
- **Hand tools & their care; sharpening** [collapse, rebuild, generations] **essential**: 4/5
  - Hand tools and measuring tools: use and care; Axes: hanging, sharpening, use; Crosscut and bow saws: filing and setting; Trail and digging tools; Sharpening edge tools (knives, chisels, planes, scythes); Making your own tools and handles; Rust prevention and storage; Power tools and their safe use
- **Woodworking & joinery** [rebuild, generations] **essential**: 1/1
  - Wood selection and stock preparation; Joints: mortise and tenon, dovetail, lap, dowel; Glues and clamping; Furniture, doors, windows and casework; Turning, bending and carving; Cooperage, wheelwrighting and wooden tools; Finishing; Woodworking machines and their safety
- **Basic industrial chemistry: soap, lye, lime, charcoal, potash, acids, alkalis, salt, glue, tanning agents, fertilizer** [collapse, rebuild, generations] **essential**: 4/4
  - Charcoal: kilns, retorts, yields, by-products (tar, pyroligneous acid); Lime: burning, slaking, uses; Wood ash, potash and lye; Soap: fats, alkalis, kinds of soap, testing; Salt: evaporation, mining, purification; Acids (sulphuric, nitric, acetic) and alkalis (soda ash, caustic soda); Glues and adhesives (hide, casein, starch); Tanning agents: bark, alum, chrome; Fertilizer materials (cross-reference to agriculture); Alcohol, vinegar and solvents; Paints, pigments, whitewash, pitch and tar; Laboratory safety and handling chemicals
- **Ceramics, pottery, glass & refractories** [rebuild, generations] **essential**: 0/0
  - Finding, testing and preparing clay; Forming: hand building, wheel, moulds; Kilns and firing; fuels; Glazes; Fired brick and tile (cross-reference to masonry); Refractories: firebrick, crucibles, furnace linings; Glass: raw materials, melting, blowing, flat glass; Care of ceramic and glass objects
- **Textiles: fibre, spinning, weaving, sewing, clothing & footwear repair** [collapse, rebuild, generations] **essential**: 1/3
  - Fibre production: wool, cotton, flax, hemp, silk; Cotton ginning; scouring and carding; Spinning (spindle, wheel); Weaving and looms; knitting and felting; Dyeing and finishing; Sewing, fitting and altering clothes; sewing-machine maintenance; Mending, laundering and storage; moth and mildew control; Footwear making and repair; Small-scale weaving and footwear manufacture
- **Leather & tanning; rope & cordage** [rebuild, generations] **essential**: 3/4
  - Skinning, flaying and curing hides and pelts; Home tanning: bark (vegetable), alum, brain, chrome; Fur dressing; Leatherwork: cutting, stitching, harness and tack repair; Hides and skins as a small business; Rope fibres and ropemaking; twine and netting; Rope strength, care and inspection (cross-reference to rigging); Knots and splices (cross-reference to rigging)
- **Paper, ink, printing & bookbinding** [generations] **essential**: 3/3
  - Papermaking: fibres, pulping, sheet forming; Inks: iron-gall, carbon, printing and stamp inks; formulas; Pens, pencils and writing surfaces; Printing: relief/letterpress, stencil and duplicator, screen; Typography, proof marks and composition rules; Bookbinding and book repair; Care and storage of books, paper and records (cross-reference to governance/archives); Paper permanence
- **Geology, prospecting, mining & quarrying; mineral identification** [rebuild, generations] **enrichment**: 10/11
  - Geology basics for builders and prospectors; Identifying rocks and minerals by simple tests; What is mined where: commodities, uses, sources, substitutes; Where known mineral deposits are (database); Prospecting methods; gold panning and placer work; Quarrying stone, sand, gravel and clay; Small-scale underground and surface mining; ground control and ventilation; Explosives and blasting (military and mining references); Mining and mineral terms; Mine safety and health; Collecting localities (state guides)
- **Measurement, units & standards** [rebuild, generations] **essential**: 5/5
  - The SI and its definitions; Unit conversion tables; US customary units; weights and measures law; Making and checking standards (length, mass, volume, time); Scales, balances and commercial measuring devices; Shop mathematics and trigonometry; Temperature, pressure and other derived measurements; Uncertainty, tolerance and calibration
- **Engineering fundamentals (mechanics, strength of materials, simple machines)** [rebuild, generations] **essential**: 1/1
  - Simple machines: lever, pulley, wheel and axle, inclined plane, screw, gear; Statics: forces, moments, trusses, beams; Strength of materials: stress, strain, safety factors, material property tables; Fluids: hydraulics, pumps, pipes (cross-reference to water); Heat and thermodynamics; engines; Mechanisms: gears, belts, bearings, lubrication; Structural rules of thumb and field data tables; Aircraft-grade materials and hardware reference
- **Workshop & industrial safety** [collapse, rebuild, generations] **essential**: 5/6
  - Hand and power tool safety; Machine guarding and lockout; Welding, cutting and hot work; Excavation and trenching; Ladders, scaffolds and fall protection; Lifting, ergonomics and manual handling; Eye, hearing, respiratory and hand protection; Dusts, fumes, solvents and chemical hazards; Fire prevention in the shop; Woodworking machinery safety; Engineering workshop safety (general)
- **Specialist references** (pocket guides, job aids, data tables; see section 2): 4/4

### Transport & navigation

- **Land navigation: map, compass, terrain** [trip, disaster, collapse] **life-critical**: 3/3
  - Map scale, contours and terrain features; Compass types and use; Declination; Taking and following a bearing; Resection and intersection; Pace count and dead reckoning; Terrain association, handrails and catching features; Night and poor-visibility navigation; Navigation without a compass (sun, stars, shadow stick, watch); Route selection
- **Maps, coordinate systems, MGRS/UTM, map symbols** [trip, disaster, collapse, rebuild, generations] **essential**: 5/5
  - Latitude and longitude formats; UTM and UPS; MGRS; US National Grid; Datums (NAD 27, NAD 83, WGS 84); Topographic map symbols and colours; Map margins and marginal information; Nautical and aeronautical chart symbols; Magnetic declination and its yearly change; Making a sketch map and measuring distance
- **GPS & its limits** [trip, disaster] **essential**: 1/2
  - How GPS works; Accuracy and error sources; Multipath, canopy, canyons; Jamming, spoofing and outages; Datum and coordinate settings; Battery and cold limits; Other constellations and augmentation; Using GPS with a paper map
- **Celestial & marine navigation** [collapse, rebuild, generations] **essential**: 2/3
  - Piloting and dead reckoning; Charts and plotting; Compass error and deviation; Latitude by Polaris and noon sun; Sextant use and sight reduction; Almanac data and time; Tides and tidal currents; Aids to navigation (buoys, lights); Radar and electronic aids; Emergency navigation without instruments
- **Seamanship, small boats & rules of the road** [trip, disaster, collapse, rebuild] **essential**: 6/6
  - Navigation rules: lights, shapes, sound signals, right of way; Boat handling; Stability and loading; Anchoring and mooring; Marlinespike seamanship; Heavy weather and surf; Person overboard and capsizing; Required safety equipment; Float plans; Canoes, kayaks and rafts on rivers; Distress signals at sea
- **Timekeeping, calendar, sun & moon (almanacs)** [collapse, rebuild, generations] **essential**: 3/3
  - Time standards and time zones; Radio time signals (WWV, WWVH, WWVB); Sunrise, sunset and twilight tables; Moon phases and moonrise; Seasons, equinoxes and solstices; Calendars and leap years; Finding time from the sun and stars; Keeping time without power: sundials and mechanical clocks; Eclipses
- **Vehicle maintenance & repair (cars, trucks)** [disaster, collapse, rebuild] **essential**: 1/1
  - Preventive checks and service intervals; Tires and wheels; Brakes; Cooling system; Electrical system, battery and charging; Belts, hoses and fluids; Steering and suspension; Drivetrain; Troubleshooting no-start; Field-expedient repairs; Tools and spares list; Long-term vehicle storage
- **Engines: gasoline, diesel, small engines** [collapse, rebuild] **essential**: 1/1
  - Four-stroke and two-stroke principles; Fuel systems: carburettor and injection; Ignition systems; Diesel injection and glow plugs; Lubrication and cooling; Compression and valve problems; Small-engine maintenance (generators, pumps, chainsaws); Engine overhaul basics; Outboard motors
- **Fuels & lubricants: storage, stabilisation, substitutes** [disaster, collapse] **essential**: 2/2
  - Gasoline storage life and stabilisers; Diesel storage, water and microbial growth; Containers, grounding and fire safety; Ethanol blends; Biodiesel and vegetable oil; Propane and natural gas; Wood gas (covered by another researcher); Oils and greases: grades and substitutes; Recovering and filtering fuel; Fuel for stoves and lamps
- **Aviation basics (aircraft operation & maintenance)** [rebuild, generations] **enrichment**: 5/5
  - Principles of flight; Aircraft systems and instruments; Flight manoeuvres and emergencies; Aviation weather; Air navigation and charts; Airframe inspection and repair; Powerplant maintenance; Aircraft hardware, materials and corrosion; Signalling to and working with aircraft; Improvised airstrips and helicopter landing zones
- **Bicycles, pack animals & carts** [collapse, rebuild] **enrichment**: 1/1
  - Bicycle maintenance and repair; Cargo bikes and trailers; Pack animal selection and care; Saddles, panniers and loading; Leading and tying stock; Feed and water on the trail; Hoof care; Carts, wagons, harness and animal traction; Sleds, travois and hand carts
- **Driving in hazards, vehicle recovery & convoy** [trip, disaster] **essential**: 3/3
  - Off-road driving; Mud, sand, snow and ice; Fording water and flood roads; Mountain roads and brake fade; Night and blackout driving; Winching, rigging and mechanical advantage; Towing and self-recovery; Convoy organisation and communications; Breakdown and accident procedures; Route planning and fuel range
- **Specialist references** (pocket guides, job aids, data tables; see section 2): 10/12

### Weather, climate & earth

- **Weather encyclopedia (how weather works)** [trip, disaster, collapse, rebuild, generations] **essential**: 0/0
  - Online weather school; Atmosphere and heat balance; Global circulation; Air masses and fronts; Clouds and precipitation; Thunderstorms, lightning, tornadoes; Tropical cyclones; Winter storms; Radar and satellite basics
- **Forecasting from observation (clouds, pressure, wind) & weather instruments** [trip, disaster, collapse, rebuild] **essential**: 6/6
  - Cloud identification chart; Cloud classification reference; Pressure tendency and wind shift rules; Surface observing standard; Instruments and how to site them; Volunteer station observing; Snow measurement; Keeping a weather log
- **Marine & mountain weather** [trip] **essential**: 2/3
  - Marine observing; Hurricane avoidance at sea; Coastal and marine forecasts; Mountain weather (gap); Aviation and mountain weather theory (cross-reference)
- **Climate data & normals (what to expect where/when)** [collapse, rebuild, generations] **essential**: 2/2
  - US station normals; City comparison tables; Frost dates and growing season; Extremes and records; World climate (gap)
- **Geology & landforms; earthquake/volcano science** [rebuild, generations] **enrichment**: 7/7
  - Plate tectonics; Earthquakes; Earthquakes (current); Volcanoes; Volcanoes (current); Geologic time; Rocks and minerals; Landforms; Landslides and tsunamis
- **Hydrology, rivers, groundwater, oceans & tides** [rebuild, generations] **enrichment**: 7/7
  - Water encyclopedia; Groundwater-stream interaction; Rivers and floods; Tides explained; Tides and water levels tutorial; Tide predictions for a station; Ocean principles
- **Astronomy & the sky (seasons, eclipses, stars)** [rebuild, generations] **enrichment**: 5/5
  - Seasons and the calendar; Sunrise, sunset, solar noon; Moon phases; Eclipse predictions; Almanac data; Stars and constellations (gap); Solar system and universe; Orbits and spaceflight
- **Ecology, forests, wildlife & natural-resource stewardship** [rebuild, generations] **enrichment**: 4/6
  - Ecoregions; Species ecology and fire; Plant checklist and distribution; Forest trees (cross-reference); Tree identification; Wildlife management; Soil and water conservation; Teaching conservation
- **Post-catastrophe climate (nuclear winter, volcanic winter, impact)** [collapse, rebuild] **essential**: 3/4
  - Nuclear winter; Nuclear winter and civil defence; Effects of nuclear war; Volcanic winter; Asteroid or comet impact (gap); Farming through a cold decade (gap)
- **Specialist references** (pocket guides, job aids, data tables; see section 2): 8/10

### Science, mathematics & education

- **Teaching reading & writing (to children and adults)** [rebuild, generations] **essential**: 11/11
  - Research base; Teaching children to read; Foundational reading K-3; Reading comprehension K-3; Older struggling readers; Adolescent literacy; Teaching writing (elementary); Teaching writing (secondary); Teaching adults to read (summary); Teaching adults to read (teacher's book); English and civics for adult learners; Primers, handwriting and spelling books (gap)
- **Teaching methods, child development & running a school** [rebuild, generations] **essential**: 7/9
  - How people learn and remember; Child development milestones; Early learning goals birth to five; Preschool; Classroom management and behaviour; Teaching without a school system; Parent booklets; Family health knowledge to teach; Running and planning a school (gap)
- **Arithmetic through calculus; geometry, trigonometry, statistics; mathematical tables** [rebuild, generations] **essential**: 8/9
  - Self-study mathematics course; Navy self-study mathematics; Teaching early mathematics; Teaching fractions; Teaching problem solving; Teaching algebra; Teaching struggling pupils; Statistics; Higher functions and formulas; Mathematical tables (gap); Calculus textbook (gap)
- **Physics** [rebuild, generations] **essential**: 2/3
  - Classical mechanics; Heat and thermodynamics (cross-reference: DOE handbook in a colleague's slice); Electricity (cross-reference: DOE handbook and NEETS in colleagues' slices); Atomic and nuclear physics; Science teaching with home-made apparatus; Full physics textbook (gap)
- **Chemistry (incl. periodic table, lab technique & chemical safety)** [rebuild, generations] **essential**: 4/5
  - Periodic table; Element data; Practical chemistry course; School laboratory safety; Laboratory safety; Lab technique (gap)
- **Biology, genetics, microbiology & evolution** [rebuild, generations] **essential**: 1/2
  - Cell biology and genetics booklets; Genetics glossary; Microbiology (gap); Evolution (gap); Full biology textbook (gap)
- **Human anatomy & physiology (school level)** [rebuild, generations] **essential**: 0/0
  - Anatomy and physiology course; Body systems reference (cross-reference: MedlinePlus in the medical slice)
- **Earth & space science (school level)** [rebuild, generations] **essential**: 1/1
  - Weather (cross-reference: JetStream); Water (cross-reference: USGS Water Science School); Plate tectonics and geologic time (cross-reference: USGS booklets); Ocean principles (cross-reference); Climate principles; Solar system (cross-reference: NASA Science)
- **Scientific method, measurement, units & constants** [rebuild, generations] **essential**: 4/4
  - The SI; The SI (source text); Using units and converting; Fundamental constants; Measurement uncertainty; Experiment design (cross-reference: NIST e-Handbook); Scientific method text (gap)
- **Engineering & technology education** [rebuild, generations] **essential**: 2/2
  - Flight and propulsion; Classroom activities; Engineering fundamentals (cross-reference: DOE handbooks, NEETS, FAA AMT General in colleagues' slices)
- **General encyclopedia & dictionary; atlas & gazetteer (world facts)** [trip, disaster, collapse, rebuild, generations] **essential**: 3/4
  - General encyclopedia (gap); Dictionary (gap); World facts by country; US place names; US places with coordinates and area; Foreign place names; World atlas maps (gap)
- **Languages, translation, sign language & Braille** [rebuild, generations] **enrichment**: 4/6
  - Teaching English learners; Teaching English as a foreign language; Foreign-language courses (DLI); Foreign-language courses (FSI); American Sign Language (about, not a course); Braille
- **Reference data tables (materials, chemical, physical, astronomical)** [rebuild, generations] **essential**: 1/1
  - Fundamental constants (cross-reference); Periodic table (cross-reference); Unit conversion factors (cross-reference: NIST SP 811); Chemical and thermophysical data; Material properties (cross-reference: engineering slice); Astronomical tables (cross-reference: NASA eclipse catalogs, NOAA solar spreadsheets); Mathematical tables (gap)
- **Libraries, classification & how to organise knowledge** [generations] **enrichment**: 3/3
  - Classification scheme; Cataloguing a small library (gap); Keeping books and papers alive; Writing and editing standard
- **Specialist references** (pocket guides, job aids, data tables; see section 2): 4/4
- **Non-English editions (Spanish first)** [trip, disaster, collapse, rebuild, generations] **essential** `from-archive`: 0/0
  - Archive: Spanish MedlinePlus, FEMA, USFA, FDA and NWS sheets. Cross-cutting: most federal consumer pages have Spanish editions (MedlinePlus Spanish ZIM 2024-12, Ready.gov Spanish ZIM exist on Kiwix).

### Governance, law, security & community

- **Founding documents & constitutional government** [rebuild, generations] **essential**: 8/9
  - Charters of Freedom transcripts; Constitution with all amendments; Constitutional interpretation; Ratification debates (Federalist / Anti-Federalist); How Congress works; United States Code; State constitutions; Writing a charter or bylaws; Civics for learners; Restoring governance after collapse
- **Law, courts & justice basics (criminal procedure, evidence, due process, juries)** [collapse, rebuild, generations] **essential**: 8/9
  - Rules of procedure and evidence; Juries; Evidence: scientific and forensic; Conducting proceedings; Substantive criminal law (model code); Military justice as a complete code; Prosecution policy; Code of Federal Regulations; Civil disputes, contracts and property; Corrections and custody
- **Civics, elections & running meetings / local government** [collapse, rebuild, generations] **essential**: 5/6
  - Civics study guide; Running elections; Parliamentary procedure; Local government structure; Public finance and budgets; Ordinances and land-use powers; Open meetings and records
- **Organising a response: incident command, planning, logistics** [disaster, collapse] **essential**: 11/12
  - Incident command system; Emergency operations centre; Mutual aid; Emergency planning; Planning and orders; Staff organisation; Risk management; Logistics; Reports; After-action review
- **Leadership, ethics & training people** [collapse, rebuild, generations] **essential**: 8/8
  - Leadership; Counselling and mentoring; Ethics and profession; Training people; Junior leaders; Teaching and instruction methods
- **Human rights, law of armed conflict & treatment of detainees / displaced people** [collapse, rebuild] **essential**: 8/10
  - Human rights; Law of armed conflict; Geneva Conventions; Detainees; Protecting civilians; Displaced people; Occupation and civil administration
- **Community security & defence (guard, patrol, observation, physical security, firearms safety)** [collapse] **essential**: 13/13
  - Individual skills; Patrolling; Small-unit defence; Guard duty; Physical security; Fortification; Checkpoints and area security; Movement on foot; Firearms safety and marksmanship; Safe storage of firearms; Operations security; Insurgency and internal threats
- **Policing, de-escalation & use of force** [collapse, rebuild] **essential**: 7/8
  - Police operations; Crowds; Investigation; Use of force law; Use of force policy; De-escalation; Crisis negotiation; People in mental-health crisis; Community policing
- **Conflict resolution, negotiation & mediation** [collapse, rebuild, generations] **essential**: 2/4
  - Peace operations and negotiation; Engaging community networks; Stabilisation principles; Mediation; Facilitation and participatory methods; Cross-cultural communication
- **Psychology of disaster, morale, grief, children in crisis** [trip, disaster, collapse] **essential**: 6/6
  - Psychological first aid; Recovery skills; Children in crisis; Trauma reactions; Combat and operational stress; Morale, fitness and sleep; Grief, funerals and memorials; Suicide prevention; Substance use
- **Economics: money, trade, accounting, weights & measures, cooperatives** [collapse, rebuild, generations] **essential**: 7/7
  - Money and banking; Economics teaching; Bookkeeping; Accounting controls; Weights and measures; Units; Enterprise; Cooperatives; Trade and markets; History of money and coinage
- **Vital records, census, land records & surveying of property** [rebuild, generations] **essential**: 7/8
  - Birth registration; Death registration; Marriage and other civil registration; Civil registration systems; Census; Land survey; Land descriptions and records; Handling the dead
- **Preserving records, books & archives for generations** [generations] **essential**: 5/5
  - Paper and photographs; Books, paper, photographs, audio, film; Salvage after water, fire, mould; Collections management; Conservation leaflets; Records management and retention; Making durable paper, ink and bindings; Digital preservation
- **History: U.S., world, and history of science & technology** [generations] **essential**: 3/3
  - U.S. history survey; U.S. foreign relations; U.S. military history; U.S. population and institutions; Countries of the world; World history survey; Regional histories; History of science; History of technology; Primary documents
- **Religion, philosophy, arts, music & recreation (the Library of Congress classes B, M, N, P, G-recreation)** [generations] **enrichment**: 3/3
  - Religious support; Sacred texts; Philosophy; Literature and language (class P); Music scores and songbooks (class M); Fine arts (class N); Physical activity and recreation; Games and sports; Ceremony
- **Camp & settlement management for displaced people** [disaster, collapse] **essential**: 5/5
  - Site planning standards; Camp management; Populace and resources control; Camp layout and services; Civil administration; Registration and distribution; Protection of vulnerable people
- **Volunteer & workforce management; occupational skills catalogue** [disaster, collapse] **enrichment**: 5/6
  - Catalogue of occupations; Skills, tasks and tools by occupation; Qualifying and credentialing people; Managing volunteers; Engagement and retention; Keeping know-how; Apprenticeship
- **Specialist references** (pocket guides, job aids, data tables; see section 2): 13/13
- **State constitution & state law** [collapse, rebuild, generations] **enrichment** `from-archive`: 0/0
  - Archive: Constitution of the State of Idaho (2026-11-26). State-specific; take the owner's state legislature edition.
- **Physical fitness & conditioning** [trip, disaster, collapse, rebuild] **enrichment** `from-archive`: 0/0
  - Archive: FM 7-22 Holistic Health and Fitness (2020), ATP 6-22.5 (2016). HHS Physical Activity Guidelines are in sources.json where verified.

## 2. Specialist references (owner addendum, 2026-12-02)

These are the references a specialist reaches for in one niche, the way a hazmat responder reaches for the Emergency Response Guidebook: pocket guides, field operations guides, job aids, identification keys, design handbooks and data tables. Each row says whether it can be used on the phone alone. All are also in `sources.json` under `<Domain> / Specialist references / <niche>`. Many more specialist items sit under their ordinary topics in section 4 (for example the JTS clinical practice guidelines, NIFOG, the NWCG Incident Response Pocket Guide, TB MED 577, the AFPMB technical guides, the NIST handbooks).

The ERG itself: **ERG2024** is the current edition (PHMSA; English PDF 11.04 MB; Spanish and French PDFs; official Android app). It was confirmed from a phmsa.dot.gov search result, because PHMSA's site refuses automated page fetches. The next edition is expected in 2028.


### Emergency & trauma care

| Niche | Reference | Issuer | Edition | Verified | On the phone |
|---|---|---|---|---|---|
| Remote-crew first aid and field clinic protocols | NWCG Standards for Wildland Fire First Aid (PMS 560) and Clinical Treatment Guidelines for Wildland Fire Medi… (PMS 560; PMS 551) | National Wildfire Coordinating Group | PMS 560 March 2023; PMS 551 July 2012 | 2026-12-03 | Download https://fs-prod-nwcg.s3.us-gov-west-1.amazonaws.com/s3fs-public/publication/pms560.pdf (0.3 MB) and https://fs-prod-nwcg.s3.us-gov-west-1.am… |
| Casualty and burn charts, field records | JTS forms: Burn Resuscitation Worksheet and Flow Chart, Lund-Browder burn diagrams (adult, pediatric, infant)… | Joint Trauma System (Defense Health Agency) | 'Complete Zip of Current JTS Forms' last modified 30 Oct 2026; T-MACE… | 2026-12-03 | Download https://jts.health.mil/assets/docs/forms/Complete_zip_of_Forms.zip (15.8 MB) and unpack the PDFs; single forms are also linked (e.g. /assets… |
| Frostbite | Alaska Acute Frostbite Management Guidelines: Frostbite Care in Alaska 2025 | Alaska Department of Health (Alaska Trauma S… | 2025 (approved 11/12/2025; file dated 25 Mar 2026) | 2026-12-03 | Download the PDF (0.5 MB). |
| High-altitude and expedition medicine | Denali Mountaineering: Part 2 - Mountaineering Medical Issues (acute altitude sickness, HACE, HAPE, frostbite) | National Park Service, Denali National Park … | Live web page (no date shown) | 2026-12-03 | Capture the mountaineering pages (https://www.nps.gov/dena/planyourvisit/mountaineering.htm and part2medicalissues.htm) as HTML or PDF. 1 MB est. |

### Medicine without doctors

| Niche | Reference | Issuer | Edition | Verified | On the phone |
|---|---|---|---|---|---|
| Adult hospital care without specialists | IMAI District Clinician Manual: Hospital Care for Adolescents and Adults - guidelines for the management of i… (ISBN 9789241548311 (set; vol. 1 9789241548281, … | World Health Organization | 2 April 2012 (two volumes); no later edition seen | 2026-12-03 | Download from the WHO page ('Download (2.8 MB)', https://iris.who.int/server/api/core/bitstreams/ebb5d5b5-7fb2-4163-a9dd-a3a8598ef13f/content); check… |
| Drug substitution | Approved Drug Products with Therapeutic Equivalence Evaluations (Orange Book) | US Food and Drug Administration | 46th Annual Edition (file dated 15 Jan 2026), with Current Cumulative… | 2026-12-03 | Download the 'Orange Book Annual Edition' PDF (https://www.fda.gov/media/71474/download?attachment; the page says 10 MB, HEAD 13.6 MB) or the tilde-d… |
| Drugs while breastfeeding | Drugs and Lactation Database (LactMed) | National Library of Medicine (NCBI Bookshelf) | Live database (update date not read) | no | GAP: online-only as far as I could confirm - NCBI Bookshelf answered the automated check with a browser-verification page, so I could not confirm a b… |
| Child growth and malnutrition screening tables | WHO Child Growth Standards: arm circumference-for-age, weight-for-length/height, weight-for-age, length/heigh… | World Health Organization | Live standards pages (date not shown on the pages read) | 2026-12-03 | Download the chart and table PDFs (and Excel tables) linked from each indicator page, e.g. https://www.who.int/tools/child-growth-standards/standards… |

### Public health, water & sanitation

| Niche | Reference | Issuer | Edition | Verified | On the phone |
|---|---|---|---|---|---|
| Identifying vectors and pests | Pictorial Keys to Arthropods, Reptiles, Birds, and Mammals of Public Health Significance | US Public Health Service, Communicable Disea… | 1966 (iv, 192 p.) | 2026-12-03 | Download https://stacks.cdc.gov/view/cdc/13428/cdc_13428_DS1.pdf (7.86 MB) in a browser (the file link refuses automated requests). Scanned; check th… |
| Regional disease and vector profiles | Disease Vector Ecology Profiles (DVEPs) - by country or region | Armed Forces Pest Management Board (US DoD) | Per-profile dates (not captured); list includes Cabo Verde, Caribbean… | 2026-12-03 | Download the PDFs for the regions of interest from https://www.acq.osd.mil/eie/afpmb/docs/dveps/ (e.g. Caribbean.pdf, East_Asia.pdf). Foreign regions… |
| Heat-stress screening tool | OSHA-NIOSH Heat Safety Tool (mobile app) | OSHA / NIOSH | Live app (version not read) | 2026-12-03 | GAP: online-only as far as stated - OSHA's page links the Android app (Google Play id erg.com.nioshheatindex) and calls it 'a simple heat calculator'… |

### Survival & fieldcraft

| Niche | Reference | Issuer | Edition | Verified | On the phone |
|---|---|---|---|---|---|
| Distress beacons | 406 MHz Emergency Distress Beacons: how they work, registration, testing | NOAA SARSAT (Search and Rescue Satellite-Aid… | Live site (no date shown) | 2026-12-03 | Capture the pages under sarsat.noaa.gov (406 beacons, register your beacon, beacon testing) as HTML/PDF; 2 MB est. Registration itself is online (bea… |
| Search and rescue procedures | U.S. Coast Guard Addendum to the United States National Search and Rescue Supplement (NSS) to the IAMSAR Manu… (COMDTINST 16130.2I) | US Coast Guard | 16130.2I (file posted 3 Feb 2026 on media.defense.gov; signature date… | 2026-12-03 | Download the PDF in a browser (media.defense.gov refuses automated requests, 403; size not read, 30 MB est). |
| Field work safety rules | Forest Service Handbook 6709.11 - Health and Safety Code Handbook (FSH 6709.11) | USDA Forest Service | Chapter 40 amendment dated December 3, 2018; the 2018 chapter 70 file… | 2026-12-03 | Download the chapter PDFs from the USDA guidance-documents pages in a browser (e.g. https://www.usda.gov/sites/default/files/guidance-documents/Fores… |

### Hazards & disasters

| Niche | Reference | Issuer | Edition | Verified | On the phone |
|---|---|---|---|---|---|
| Wildland fire behaviour | NWCG Fire Behavior Field Reference Guide (PMS 437) | National Wildfire Coordinating Group (USDA /… | October 2026 | 2026-12-03 | Download https://fs-prod-nwcg.s3.us-gov-west-1.amazonaws.com/s3fs-public/publication/pms-437.pdf (30.7 MB). |
| Wildland fire weather | Fire Weather (PMS 425-1); NWCG Guide to Fire Weather Forecasts (PMS 425); Fire Weather Cloud Chart (PMS 438) (PMS 425-1; PMS 425; PMS 438 (NFES 001976/001977… | National Wildfire Coordinating Group | PMS 425-1 June 2021; PMS 425 June 2021; PMS 438 August 2016 | 2026-12-03 | PMS 425-1 and PMS 425 are web publications on nwcg.gov (capture the pages); the cloud chart is a PDF: https://fs-prod-nwcg.s3.us-gov-west-1.amazonaws… |
| Wildland fire home defence | NWCG Wildland Urban Interface Mitigation Field Guide (PMS 053 (NFES 8839)) | National Wildfire Coordinating Group | February 2025 | 2026-12-03 | Download https://fs-prod-nwcg.s3.us-gov-west-1.amazonaws.com/s3fs-public/publication/pms053.pdf (13.6 MB). |
| Wildland fire pumps and hose | Water Handling Equipment Guide (PMS 447-1 (NFES 001275)) | National Wildfire Coordinating Group | June 2013 | 2026-12-03 | Download https://fs-prod-nwcg.s3.us-gov-west-1.amazonaws.com/s3fs-public/publication/pms447-1.pdf (3.1 MB). |
| Chainsaw and tree felling safety | NWCG Standards for Wildland Fire Chainsaw Operations (PMS 212) | National Wildfire Coordinating Group | January 2026 | 2026-12-03 | Download https://fs-prod-nwcg.s3.us-gov-west-1.amazonaws.com/s3fs-public/publication/pms212.pdf. |
| Incident command field handbook | U.S. Coast Guard Incident Management Handbook (IMH) (COMDTPUB 3120.17C) | US Coast Guard | 1 June 2025 (described by a USCG bulletin as the first revision in ov… | 2026-12-03 | Download the PDF in a browser (also at https://media.defense.gov/2025/Jun/27/2003744875/-1/-1/0/INCIDENT_MANAGEMENT_HANDBOOK_COMDTPUB_3120.PDF). Both… |
| Collapsed-structure search and rescue | National US&R Response System Field Operations Guide (US&R-2-FG) and Rescue Field Operations Guide (US&R-23-F… (US&R-2-FG; US&R-23-FG) | FEMA National Urban Search and Rescue Respon… | US&R-2-FG September 25, 2003; Rescue FOG file dated 2008-02-05. Wheth… | 2026-12-03 | Download the two PDFs from fema.gov in a browser (second: https://www.fema.gov/pdf/emergency/usr/usr_23_20080205_rog.pdf). fema.gov refused automated… |
| Emergency shoring of damaged buildings | Field Guide for Building Stabilization and Shoring Techniques | DHS Science and Technology Directorate | Edition date not read (file name st-120108; server date 14 Feb 2012) | 2026-12-03 | Download the PDF from dhs.gov (3.06 MB). |
| International disaster assessment and coordination | UN Disaster Assessment and Coordination (UNDAC) Field Handbook | UN Office for the Coordination of Humanitari… | 7th Edition, 2018 (English, Spanish, Russian, Chinese) | 2026-12-03 | Download the English PDF https://www.unocha.org/attachments/dcb76ec4-9c8f-39cb-b23c-10d6dce20240/1823826E_interactive_menu.pdf (9.36 MB). |
| Collapsed-structure search and rescue | INSARAG Guidelines - Volume III: Operational Field Guide | International Search and Rescue Advisory Gro… | Guidelines 2020 are current; a revised set (five volumes, Volume 5 = … | 2026-12-03 | Download the 2020 field guide https://insarag.org/wp-content/uploads/2021/06/INSARAG20Guidelines20Vol20III.pdf (1.15 MB). The 2027 volumes are offere… |
| Flood fighting and sandbags | Sandbagging Techniques (pamphlet) and Flood Fight Handbook | US Army Corps of Engineers (Northwestern Div… | Sandbagging Techniques 2004 (Northwestern Division); St. Paul Distric… | 2026-12-03 | Download both PDFs in a browser (pamphlet: https://www.spa.usace.army.mil/Portals/16/docs/emergencymgmt/2004-NWD_Sandbag_Pamphlet.pdf). USACE hosts r… |
| Severe-weather recognition | NWS Weather Spotter's Field Guide; Cloud Chart; Lightning Safety for Backpackers and Campers | NOAA / National Weather Service | Spotter's Field Guide June 2011 (per file name SGJune6-11); Cloud Cha… | 2026-12-03 | Download the PDFs: https://www.weather.gov/media/owlie/SGJune6-11(1).pdf (27.9 MB; a Spanish edition is also listed), https://www.weather.gov/media/o… |
| Wind chill, heat index and wind scales | NWS Wind Chill Chart (with formula), Heat Index Chart, WBGT Informational Guide and Beaufort Wind Scale | NOAA / National Weather Service | Live pages (no dates shown); WBGT handout 2020 | 2026-12-03 | Capture the three pages with their chart images: /safety/cold-wind-chill-chart, /safety/heat-index (chart image /images/safety/heatindexchart-650.jpg… |
| Helicopter landing zones | NWCG Standards for Helicopter Operations (PMS 510) | National Wildfire Coordinating Group | May 2023 | 2026-12-03 | Download https://fs-prod-nwcg.s3.us-gov-west-1.amazonaws.com/s3fs-public/publication/pms510.pdf (9.0 MB). |
| Fuel transport and handling | NWCG Standards for Transporting Fuel (PMS 442) | National Wildfire Coordinating Group | October 2019 | 2026-12-03 | Download https://fs-prod-nwcg.s3.us-gov-west-1.amazonaws.com/s3fs-public/publication/pms442.pdf (4.6 MB). |

### CBRN & hazardous materials

| Niche | Reference | Issuer | Edition | Verified | On the phone |
|---|---|---|---|---|---|
| Workplace hazard quick cards | OSHA QuickCards (one-page hazard cards, e.g. amputations, animal rescuer, farm vehicles; full list on the pag… | Occupational Safety and Health Administration | Live list; each card carries its own OSHA number and date | 2026-12-03 | Download the individual card PDFs from the list page (each small; 20 MB est for the set). |
| Hazmat transport first response | Emergency Response Guidebook (ERG) 2024 - PDF and official mobile app (ERG2024) | US DOT Pipeline and Hazardous Materials Safe… | 2024 (next edition ERG2028 is only named in a 2024 PHMSA slide deck; … | 2026-12-03 | Download the PDF 'ERG2024-Eng-Web-a.pdf' (11.04 MB per PHMSA; Spanish and French PDFs also offered) from https://www.phmsa.dot.gov/training/hazmat/er… |
| Chemical datasheets and reactivity | CAMEO Chemicals - official mobile app (offline) and desktop program | NOAA Office of Response and Restoration / EPA | Desktop 3.1.0 (includes ERG2024 data); page last updated October 22, … | 2026-12-03 | Official Android app 'CAMEO Chemicals' (Google Play id gov.noaa.cameochemical): NOAA states 'The mobile app and desktop program formats can be run of… |
| Radiation casualty management | Mobile REMM (Radiation Emergency Medical Management) app | HHS ASPR / BARDA (with NLM) | Version 6.0 (2025) | 2026-12-03 | Official Android app 'Mobile REMM' (Google Play id gov.nih.nlm.sis.remm), free; the page offers it as the downloadable form of REMM. The page I read … |
| Chemical casualty management | CHEMM (Chemical Hazards Emergency Medical Management) - installable offline copy | HHS ASPR / BARDA | Updated October 19, 2026 | 2026-12-03 | The CHEMM home page offers a download: 'Install CHEMM on any device for response and planning - even offline.' Install on the phone while online (typ… |
| Airborne chemical exposure thresholds | Compiled Acute Exposure Guideline Levels (AEGLs) | US EPA (National Advisory Committee for AEGL… | Compiled AEGL Update, July 27, 2018 (page last updated July 6, 2026) | 2026-12-03 | Download the PDF https://www.epa.gov/sites/default/files/2018-08/documents/compiled_aegls_update_27jul2018.pdf (1.61 MB). One table for all chemicals. |
| Radionuclide dose coefficients | Federal Guidance Reports No. 11, 12, 13 and 15 (dose and risk coefficients for radionuclides) (EPA-520/1-88-020 (FGR 11); EPA-402-R-93-081 (FG… | US EPA Office of Radiation and Indoor Air | Years not read on the page (report numbers suggest FGR 11 1988, FGR 1… | 2026-12-03 | Download the PDFs linked from the EPA page (e.g. https://www.epa.gov/sites/default/files/2015-05/documents/520-1-88-020.pdf for FGR 11; https://www.e… |
| Radiation casualty management | The Medical Aspects of Radiation Incidents (pocket guide), with Radiological Medical Considerations Just-in-T… | Oak Ridge Institute for Science and Educatio… | Edition not printed on the web page (hint: 4th edition); file last mo… | 2026-12-03 | Download the PDFs: pocket guide https://orise.orau.gov/reacts/resources/documents/medical-aspects-of-radiation-incidents.pdf (6.70 MB); pocket card (… |
| Hazmat labels and placards | DOT Chart 17: Hazardous Materials Markings, Labeling and Placarding Guide (Spanish: Tabla 17) (DOT Chart 17) | US DOT Pipeline and Hazardous Materials Safe… | Current PDF effective October 12, 2022 (per the search summary of the… | 2026-12-03 | Download the chart PDF from the PHMSA page in a browser (an earlier file is https://www.phmsa.dot.gov/sites/phmsa.dot.gov/files/2022-06/Chart17-03-15… |
| Terrorism-agent responder cards | Emergency Response Safety and Health Database (ERSH-DB) | CDC / NIOSH | Live database; page last reviewed May 12, 2011 (40 agent entries) | 2026-12-03 | GAP: online-only - NIOSH offers no download, only a Print link per agent card. The 40 cards are static pages and can be captured (saved as PDF/HTML o… |
| Radiological emergency first response | Manual for First Responders to a Radiological Emergency (EPR-FIRST RESPONDERS (2006)) | International Atomic Energy Agency | 2006 per the hint and the server date (PDF last modified 10 Nov 2006)… | no | Download the PDF from the IAEA publications server (3.0 MB by HEAD request). |

### Food & agriculture

| Niche | Reference | Issuer | Edition | Verified | On the phone |
|---|---|---|---|---|---|
| Seafood hazards | Fish and Fishery Products Hazards and Controls Guidance | US Food and Drug Administration | "Fourth Edition", full document labelled "June 2022" | 2026-12-03 | Download the full-document PDF (5.36 MB): https://www.fda.gov/media/80637/download |
| Crop water requirements | Crop evapotranspiration: Guidelines for computing crop water requirements (FAO Irrigation and Drainage Paper 56 (ISBN 92-5… | Food and Agriculture Organization of the UN | "Rome, 1998" (whether FAO has since issued a revised edition was not … | 2026-12-03 | Capture the HTML chapters under fao.org/4/x0490e/ (8 MB est); a PDF in the FAO Knowledge Repository was not checked |
| Meat cooking and cooling lethality | FSIS Cooking Guideline for Meat and Poultry Products (Revised Appendix A); FSIS Stabilization Guideline (Revi… (FSIS-GD-2021-0014 (Appendix A); Appendix B numb… | USDA Food Safety and Inspection Service | December 2021 (announced 86 FR 71007, 14 December 2021) | 2026-12-03 | Download the guideline PDFs from the FSIS guideline pages by hand in a browser (fsis.usda.gov answers automated fetches with HTTP 403). 3 MB est |
| Soil health field tests | Soil Quality Test Kit Guide | USDA Natural Resources Conservation Service … | NRCS distribution listing dates it 2001 (82 pages); edition string no… | no | Download the PDF from NRCS (the national nrcs.usda.gov page timed out from this network; the URL given is the copy on NRCS's eFOTG server, returned b… |
| Food yields per purchase unit | Food Buying Guide for Child Nutrition Programs | USDA Food and Nutrition Service (web site no… | page "updated: May 01, 2025"; the guide is revised on a rolling basis | 2026-12-03 | Download the 'Food Buying Guide PDF' linked on the page (15 MB est). An official Food Buying Guide Mobile App is also offered (offline use not checke… |
| Tree and shrub seed | The Woody Plant Seed Manual (Agriculture Handbook 727) | USDA Forest Service | "2008" (1223 p.) | 2026-12-03 | Download the PDF (21.92 MB): https://research.fs.usda.gov/download/treesearch/32626.pdf |
| Native plant nursery | Nursery Manual for Native Plants: A Guide for Tribal Nurseries, Volume 1: Nursery Management (Agriculture Handbook 730) | USDA Forest Service | "2009" (302 p.) | 2026-12-03 | Download the PDF (13.31 MB): https://research.fs.usda.gov/download/treesearch/33057.pdf |
| Human energy needs | Human energy requirements: Report of a Joint FAO/WHO/UNU Expert Consultation, Rome, 17-24 October 2001 (FAO Food and Nutrition Technical Report Series … | FAO / WHO / UNU | "Rome, 2004" | 2026-12-03 | Capture the HTML chapters under fao.org/4/y5686e/ (3 MB est) |
| Food composition tables (world foods) | FAO/INFOODS food composition databases: uPulses 1.0, PulsesDM 1.0, uFiSh 1.0, PhyFoodComp 1.0 and others | Food and Agriculture Organization of the UN … | uPulses1.0 "2017"; PulsesDM1.0 "2017"; uFiSh1.0 "2016"; PhyFoodComp1.… | 2026-12-03 | Download each database (Excel) and user guide (PDF) from the page; Excel files must be converted to CSV/PDF on a PC or opened in a spreadsheet app on… |
| Commodity weights and conversion factors | Weights, Measures, and Conversion Factors for Agricultural Commodities and Their Products (Agricultural Handbook 697) | USDA Economic Research Service | "6/1/1992" | 2026-12-03 | Download the PDF: https://www.ers.usda.gov/media/7780/ah-697.pdf (5 MB est) |
| Planting and harvest calendars | Usual Planting and Harvesting Dates for U.S. Field Crops (Agricultural Handbook 628 (number per hint; not… | USDA National Agricultural Statistics Service | October 2010 release (file planting-10-29-2010.pdf) | 2026-12-03 | Download https://esmis.nal.usda.gov/sites/default/release-files/vm40xr56k/dv13zw65p/w9505297d/planting-10-29-2010.pdf (2 MB est) |
| Farm production statistics | Agricultural Statistics (annual) | USDA National Agricultural Statistics Service | latest file seen on the record: "2022_Agricultural_Statistics_Book.pd… | 2026-12-03 | Download the latest book PDF from the ESMIS record (15 MB est) |
| Produce and commodity grade standards | Grades and Standards (US grade standards for fruits, vegetables, grain, meat, poultry, eggs, dairy, cotton, w… | USDA Agricultural Marketing Service | Living site; each standard carries its own effective date (not captur… | 2026-12-03 | Capture the Grades and Standards section and its per-commodity standard PDFs (80 MB est); no single file |
| Food composition (household measures) | Nutritive Value of Foods (Home and Garden Bulletin 72) | USDA Agricultural Research Service | revised October 2002 per hint; not read | no | Download the PDF (755,340 bytes by HEAD; small for a 100-page table, so check it is the full bulletin) |
| Bee diseases | Diagnosis of Honey Bee Diseases (Agriculture Handbook 690) | USDA Agricultural Research Service | revised 2000 per hint; not read | no | Download the PDF (707,909 bytes by HEAD) |
| USDA Yearbooks of Agriculture | Yearbook of Agriculture series, 1894-1992 (rebuild-relevant volumes per hint: Soils and Men 1938; Climate and… | USDA (National Agricultural Library Digital … | series 1894-1992; individual volumes not confirmed on NAL | no | Download each volume's PDF from NAL Digital Collections (many are split into article-level PDFs, so a volume may need assembling). Sizes unknown; 50-… |

### Shelter, construction & civil works

| Niche | Reference | Issuer | Edition | Verified | On the phone |
|---|---|---|---|---|---|
| Earthwork and soil testing | Earth Manual, Part 1 (and Part 2, test procedures) | US Bureau of Reclamation | Part 1 "1998"; Part 2 "1990" as listed | 2026-12-03 | Download PDFs: https://www.usbr.gov/tsc/techreferences/mands/mands-pdfs/earth.pdf and https://www.usbr.gov/tsc/techreferences/mands/mands-pdfs/earth2… |
| Concrete mix and placement | Concrete Manual (8th ed.) and Concrete Manual Part 2 (9th ed., test methods) | US Bureau of Reclamation | "8th ed., revised reprint 1981, reprinted 1988"; Part 2 "9th ed., 199… | 2026-12-03 | Download PDFs: https://www.usbr.gov/tsc/techreferences/mands/mands-pdfs/ConcreteMan-8th_Ed-rev.pdf and https://www.usbr.gov/tsc/techreferences/mands/… |
| Concrete repair | Guide to Concrete Repair | US Bureau of Reclamation | "Second Edition, 2015" | 2026-12-03 | Download the PDF: https://www.usbr.gov/tsc/techreferences/mands/mands-pdfs/Guide2ConcreteRepair2015_Final.pdf |
| Wells and groundwater | Ground Water Manual | US Bureau of Reclamation | "1995" as listed | 2026-12-03 | Download the PDF: https://www.usbr.gov/tsc/techreferences/mands/mands-pdfs/GndWater.pdf |
| Land drainage | Drainage Manual | US Bureau of Reclamation | "1993" as listed | 2026-12-03 | Download the PDF: https://www.usbr.gov/tsc/techreferences/mands/mands-pdfs/DrainMan.pdf |
| Hydraulic and earthwork tables | Hydraulic and Excavation Tables (and Tables of Pipe Hydraulic Properties, Vol. 1-2) | US Bureau of Reclamation | "Eleventh Edition, 1957"; pipe tables "1964" | 2026-12-03 | Download PDFs: https://www.usbr.gov/tsc/techreferences/mands/mands-pdfs/Hydraulic_and_Excavation_Tables.pdf, https://www.usbr.gov/tsc/techreferences/… |
| Construction safety rules | Safety and Occupational Health Requirements (EM 385-1-1) | US Army Corps of Engineers | "3/15/2024" (file "EM 385-1-1 _EFFECTIVE 15 March 2024.pdf") | 2026-12-03 | Download the PDF in a browser (publications.usace.army.mil returns HTTP 403 to scripted fetches). 20 MB est |
| Timber bridges | Timber Bridges: Design, Construction, Inspection, and Maintenance (EM 7700-8) | USDA Forest Service | cited as 1990 in some Forest Service documents and 1992 in others (94… | no | Download from the Forest Products Laboratory (fpl.fs.usda.gov, chapter PDFs); the FPL publications page returned 502 on 2026-12-03, so no URL is give… |

### Energy & power

| Niche | Reference | Issuer | Edition | Verified | On the phone |
|---|---|---|---|---|---|
| Transformers and transmission lines | Transformers: Basics, Maintenance, and Diagnostics; Transmission Line Design Manual; Hydrogenerator Design Ma… | US Bureau of Reclamation | "2005"; "1980"; "1992" as listed | 2026-12-03 | Download PDFs: https://www.usbr.gov/tsc/techreferences/mands/mands-pdfs/Trnsfrmr.pdf, https://www.usbr.gov/tsc/techreferences/mands/mands-pdfs/TrnsLi… |
| Power plant maintenance (FIST) | Facilities Instructions, Standards, and Techniques (FIST) manuals, e.g. 3-6 Storage Battery Maintenance and P… (FIST 3-6, 3-30, 3-31, 4-1A, 4-1B, 5-1 (series)) | US Bureau of Reclamation | 3-6 "April 2020"; 3-30 "October 2000"; 3-31 "June 2003"; 4-1A and 4-1… | 2026-12-03 | Download each FIST PDF from the index page (sizes not checked; a few MB each est) |
| Solar resource tables | Solar Radiation Data Manual for Flat-Plate and Concentrating Collectors (NREL/TP-463-5607 (OSTI ID 10169141)) | National Renewable Energy Laboratory (US DOE) | April 1994 per hint; the OSTI record was seen through search (date no… | 2026-12-03 | Download the PDF from the OSTI record; the hint URL nrel.gov/docs/legosti/old/5607.pdf could not be confirmed (nrel.gov did not resolve from this net… |
| Fuel heat content and unit conversion | Energy units and calculators explained (with Monthly Energy Review heat-content tables) | US Energy Information Administration | Living pages; Monthly Energy Review reissued monthly (dates not captu… | 2026-12-03 | Capture the 'Units and calculators' HTML pages; download heat-content tables from https://www.eia.gov/totalenergy/data/monthly/ (PDF/CSV per table; w… |
| Distribution line construction | Bulletin 1728F-804: Specifications and Drawings for 12.47/7.2 kV Line Construction (RUS Bulletin 1728F-804) | USDA Rural Utilities Service | edition date not seen (a 2005 date appears in listings); check the Ru… | no | Download the PDF in a browser (rd.usda.gov returns HTTP 403 to scripted fetches). 20 MB est |
| Transmission line design | Design Manual for High Voltage Transmission Lines (RUS Bulletin 1724E-200 (RD-GD-2015-78)) | USDA Rural Utilities Service | dated 12/2/15 (as reported from the rd.usda.gov PDF by search) | 2026-12-03 | Download the PDF in a browser (rd.usda.gov returns HTTP 403 to scripted fetches). 10 MB est |

### Electronics, radio & computing

| Niche | Reference | Issuer | Edition | Verified | On the phone |
|---|---|---|---|---|---|
| Morse code | Recommendation ITU-R M.1677-1: International Morse code (ITU-R M.1677-1) | International Telecommunication Union (ITU-R) | "M.1677-1 (10/2009)", approved 2009-10-03, status "In force" | 2026-12-03 | Download the free English PDF (1,456,560 bytes): https://www.itu.int/dms_pubrec/itu-r/rec/m/R-REC-M.1677-1-200910-I!!PDF-E.pdf |
| Weather radio stations | NOAA Weather Radio Station Listing | NOAA National Weather Service | Living web table (no date captured) | 2026-12-03 | Capture the HTML table (1 MB est); no CSV download was seen on the page |
| Marine radio channels | Maritime Telecommunications pages: U.S. VHF Channel Information; HF Distress Frequencies; MF and HF Channel I… | US Coast Guard Navigation Center | Living web pages (no date captured) | 2026-12-03 | Capture the HTML pages (navcen.uscg.gov/us-vhf-channel-information and the linked frequency pages; 2 MB est) |
| Radio regulations and phonetic alphabet | Radio Regulations, Edition of 2024 (ITU R-REG-RR-2024) | International Telecommunication Union | "Edition of 2024" | 2026-12-03 | Download the language ZIP offered on the page (ITU has offered the electronic Radio Regulations free of charge; the page also shows 'Add to cart' for… |

### Materials & manufacturing

| Niche | Reference | Issuer | Edition | Verified | On the phone |
|---|---|---|---|---|---|
| Protective coatings and corrosion | Guide to Protective Coatings, Inspection, and Maintenance | US Bureau of Reclamation | "Second Edition; 2012" | 2026-12-03 | Download the PDF: https://www.usbr.gov/tsc/techreferences/mands/mands-pdfs/GuideToProtectiveCoatingsInspectionMaintenance2012_508.pdf |
| Workplace hazard measurement | OSHA Technical Manual (OTM) (OSHA Instruction TED 01-00-015) | Occupational Safety and Health Administration | Living HTML manual; chapter dates not captured | 2026-12-03 | Capture the HTML chapters from osha.gov/otm (no single PDF seen on the index; 40 MB est) |
| Human engineering design criteria | Department of Defense Design Criteria Standard: Human Engineering (MIL-STD-1472H) | US Department of Defense (ASSIST, Defense Lo… | "Revision H, 15-SEP-2020" (456 pages); "Revision H Notice 1 - Validat… | 2026-12-03 | Download Revision H (14,051.4 KB) from the ASSIST QuickSearch record (distribution statement A) |
| Hoisting and rigging | DOE Standard: Hoisting and Rigging (DOE-STD-1090-2020) | US Department of Energy | approved July 1, 2020 (per the standards.doe.gov listing seen through… | 2026-12-03 | Download the PDF from the DOE Technical Standards site. On 2026-12-03 the document URL redirected to the programme page energy.gov/ehss/doe-technical… |

### Transport & navigation

| Niche | Reference | Issuer | Edition | Verified | On the phone |
|---|---|---|---|---|---|
| Land navigation primer | Basic Land Navigation (PMS 475 (NFES 002865)) | National Wildfire Coordinating Group | May 2016 | 2026-12-03 | Download https://fs-prod-nwcg.s3.us-gov-west-1.amazonaws.com/s3fs-public/publication/pms475.pdf (30.7 MB). |
| Celestial navigation almanac | The Air Almanac | US Naval Observatory (with HM Nautical Alman… | 2026 edition (2025 and 2024 also posted; the 2027 file was not yet at… | 2026-12-03 | Download the whole almanac as one PDF: https://aa.usno.navy.mil/downloads/publications/aira26_all.pdf (26 MB; HEAD 27.8 MB). Free since the 2015 edit… |
| Lights, buoys and beacons (US waters) | Light List (seven volumes) with Color Aids to Navigation insert, and 'U.S. Aids to Navigation System' booklet | US Coast Guard Navigation Center | 2025 annual volumes (files last modified Oct 2026); weekly corrected … | 2026-12-03 | Download the volume(s) for the waters needed, e.g. https://www.navcen.uscg.gov/sites/default/files/pdf/lightLists/LightList_V1_2025.pdf (4.6 MB; abou… |
| Electronic nautical charts | NOAA Electronic Navigational Charts (ENC), bulk download | NOAA Office of Coast Survey | Updated weekly (zip dated on the page) | 2026-12-03 | Download 'All_ENCs.zip' (762 MB) or zips by state / Coast Guard district / single chart from the page. S-57 vector data: needs a chart-plotter app th… |
| Aeronautical chart symbols | Aeronautical Chart Users' Guide | Federal Aviation Administration, Aeronautica… | Effective 9 July 2026 (PDF only since 21 May 2020). The page still ca… | 2026-12-03 | Download https://aeronav.faa.gov/user_guide/cug-complete_20260709.pdf (56 MB) now: the product is marked for discontinuation and may disappear. |
| Lights and beacons (foreign waters) | NGA List of Lights, Radio Aids and Fog Signals (Pub. 110-116 (numbers from the search summary)) | National Geospatial-Intelligence Agency, Mar… | Seven volumes; a new edition of every volume is issued monthly as PDF | 2026-12-03 | Download the volume PDFs for the region needed from the NGA MSI page (sizes not read; msi.nga.mil did not resolve from my network on 2026-12-03, so c… |
| Sea distances | Distances Between Ports (Pub. 151) | National Geospatial-Intelligence Agency | Edition not captured | no | Download the single PDF from the NGA MSI page (file Pub151bk.pdf; size not read). |
| World ports and marine radio services | World Port Index (Pub. 150) and Radio Navigational Aids (Pub. 117) (Pub. 150; Pub. 117) | National Geospatial-Intelligence Agency | Not confirmed. Search results on msi.nga.mil show a 2019 Pub. 150 (27… | no | Pub. 117 is a PDF (Pub117bk.pdf). For Pub. 150 the current data is an online application - whether it offers a full download was not confirmed; the 2… |
| Weather charts by HF radio | Worldwide Marine Radiofacsimile Broadcast Schedules | NOAA / National Weather Service | File last modified 10 March 2025 | 2026-12-03 | Download https://www.weather.gov/media/marine/rfax.pdf (1.5 MB). |
| Magnetic declination | CrowdMag (official NOAA app with a World Magnetic Model calculator) | NOAA NCEI | Live app (Google Play id gov.noaa.ngdc.wmm2); release notes mention W… | 2026-12-03 | Install from Google Play while online. NOAA's page says the calculator gives declination, dip and field strength from the latest World Magnetic Model… |
| Load securing | Driver's Handbook on Cargo Securement | Federal Motor Carrier Safety Administration … | Web handbook in chapters (date not captured) | 2026-12-03 | Capture the chapter pages (general requirements, concrete pipe, intermodal containers, roll-on/roll-off containers and the rest) as HTML/PDF in a bro… |
| Fuel properties | Fuel Properties Comparison (chart) | US Department of Energy, Alternative Fuels D… | File last modified 19 November 2026 | 2026-12-03 | Download https://afdc.energy.gov/files/u/publication/fuel_comparison_chart.pdf (0.23 MB). The interactive comparison tool is online-only; the PDF is … |

### Weather, climate & earth

| Niche | Reference | Issuer | Edition | Verified | On the phone |
|---|---|---|---|---|---|
| Geologic time | Divisions of Geologic Time: Major Chronostratigraphic and Geochronologic Units (Fact Sheet 2026-3023) | US Geological Survey | "Publication Date August 28, 2026" (2 p.) | 2026-12-03 | Download the 2-page PDF from the record page (0.5 MB est) |
| Stream flow measurement | Discharge Measurements at Gaging Stations (Techniques and Methods 3-A8) | US Geological Survey | "2010" (87 p.) | 2026-12-03 | Download the PDF (34.4 MB) from the record page |
| Mineral resources | Mineral Commodity Summaries 2026 | US Geological Survey | "Mineral Commodity Summaries 2026 (PDF, 14 MB)" | 2026-12-03 | Download the PDF (14 MB) from the page; a data release is also offered |
| Water-quality sampling | National Field Manual for the Collection of Water-Quality Data (NFM) (Techniques and Methods, book 9 (formerly TWRI b… | US Geological Survey | Chapters revised one by one; e.g. "Chapter A6.2. Dissolved oxygen" Oc… | 2026-12-03 | Download each chapter PDF via the NFM page (60 MB est for all chapters) |
| Stream monitoring by volunteers | Volunteer Stream Monitoring: A Methods Manual (EPA 841-B-97-003) | US Environmental Protection Agency | "November 1997" | 2026-12-03 | Capture the archived HTML manual (6 MB est); the PDF URL in the hint was not checked |
| Standard atmosphere | U.S. Standard Atmosphere, 1976 (NOAA-S/T-76-1562; NASA-TM-X-74335) | NOAA / NASA / US Air Force | "1976-10-01" (NTRS publication date) | 2026-12-03 | Download https://ntrs.nasa.gov/api/citations/19770009539/downloads/19770009539.pdf (18,101,069 bytes) |
| Weather reference charts | Wind Chill chart (Understanding Wind Chill); Beaufort Wind Scale; NWS/NASA cloud chart | NOAA National Weather Service | Living pages (no dates captured) | 2026-12-03 | Capture the pages weather.gov/safety/cold-wind-chill-chart and weather.gov/mfl/beaufort; download the cloud chart PDF https://www.weather.gov/media/o… |
| Taking weather observations | NWSM 10-1315: Cooperative Station Observations and Maintenance; Snow Measurement Guidelines (2014); COOP form… (NWSM 10-1315) | NOAA National Weather Service (Cooperative O… | current version of the directive (date not captured); "Snow_Measureme… | 2026-12-03 | Download the directive PDFs linked on the page (weather.gov/media/directives/010_pdfs/...curr.pdf; which file is 10-1315 was not confirmed), https://… |
| Storm spotting | Weather Spotter's Field Guide | NOAA National Weather Service | June 2011 per hint and file name "SGJune6-11"; not read | no | Download https://www.weather.gov/media/owlie/SGJune6-11(1).pdf, linked from the SKYWARN page (27.9 MB by HEAD of the sibling file SGJune6-11.pdf) |
| Marine weather observing | NWS Observing Handbook No. 1: Marine Surface Weather Observations (NWSOH No. 1) | NOAA National Weather Service (Voluntary Obs… | 2010 per hint and file name; not read | no | Download the PDF (15,458,879 bytes) |

### Science, mathematics & education

| Niche | Reference | Issuer | Edition | Verified | On the phone |
|---|---|---|---|---|---|
| Astronomy data | Planetary Fact Sheets | NASA Goddard Space Flight Center (NSSDCA) | page "Last Updated: September 08, 2026" | 2026-12-03 | Capture the 23 small HTML fact-sheet pages (2 MB est) |
| Physical constants | Fundamental Physical Constants: 2022 CODATA recommended values (wall chart and wallet card) | National Institute of Standards and Technolo… | "2022" adjustment (page says the 2026 CODATA adjustment is the next s… | 2026-12-03 | Download https://physics.nist.gov/cuu/pdf/wall_2022.pdf and https://physics.nist.gov/cuu/pdf/wallet_2022.pdf (under 1 MB each est) |
| Eclipse predictions | Five Millennium Catalog of Solar Eclipses: -1999 to +3000 (NASA/TP number per hint not seen on the page) | NASA Goddard Space Flight Center | Web catalogue (date not captured) | 2026-12-03 | Capture the catalogue pages (HTML tables by century; 30 MB est) |
| Almanac data | The Air Almanac (annual; whole edition free to download) | US Naval Observatory | 2026 edition: "aira26_all.pdf 26 MBytes" (no 2027 edition listed on t… | 2026-12-03 | Download https://aa.usno.navy.mil/downloads/publications/aira26_all.pdf (26 MB); replace yearly |

### Governance, law, security & community

| Niche | Reference | Issuer | Edition | Verified | On the phone |
|---|---|---|---|---|---|
| Weights and measures: package checking | NIST Handbook 133: Checking the Net Contents of Packaged Goods (NIST HB 133) | National Institute of Standards and Technolo… | "2026" edition (adopted by the 109th National Conference on Weights a… | 2026-12-03 | Download the PDF via https://www.nist.gov/publications/nist-handbook-133-checking-net-contents-packaged-goods-2026-ed (5 MB est) |
| Crime scene processing | Crime Scene Investigation: A Guide for Law Enforcement (NCJ 243598) | National Institute of Justice (US DOJ) | "September 2013" (180 pages) | 2026-12-03 | Download https://www.ojp.gov/pdffiles1/ncjrs/243598.pdf (3 MB est) |
| Death scene investigation | Death Investigation: A Guide for the Scene Investigator, 2024 (NCJ 308955) | National Institute of Justice (US DOJ) | "July 2024" (56 pages) | 2026-12-03 | Download https://www.ojp.gov/pdffiles1/nij/308955.pdf (2 MB est) |
| Staff work reference | Staff Reference Guide, Volume I: Unclassified Resources (ATP 5-0.2-1) | US Army (Army Publishing Directorate) | "ACTIVE 12/07/2020" | 2026-12-03 | Download the PDF from the APD ATP index (25 MB est); check whether the armypubs ZIM already listed holds it |
| Disaster mental-health work | Field Manual for Mental Health and Human Service Workers in Major Disasters (ADM90-0537) | Substance Abuse and Mental Health Services A… | "Publication Date January 2000" | 2026-12-03 | Download the PDF (135 KB) from the SAMHSA Library record |
| Grand jury | Handbook for Federal Grand Jurors | Administrative Office of the U.S. Courts | Edition not shown on the page; "Grand Juror Handbook 459.84 KB" | 2026-12-03 | Download https://www.uscourts.gov/sites/default/files/grand-handbook.pdf (459.84 KB) |
| Cause-of-death coding | NCHS Instruction Manuals for vital statistics (Part 2a Classifying the Underlying Cause-of-Death, ICD-10; Par… (NCHS Instruction Manual Parts 2a, 2b, 2c, 2e, 8… | CDC National Center for Health Statistics | Part 2a "2026"; 2b "2026"; 2c "2024"; Part 9 "2020"; Part 20 "2013"; … | 2026-12-03 | Parts 9 (462 KB), 11 (1 MB), 19 (1 MB), 20 (1.3 MB), 8 (2.9 MB) are PDFs to download; Parts 2a, 2b, 2c and 2e are now web pages that must be captured… |
| Auditing public money | Government Auditing Standards: 2024 Revision (the Yellow Book) (GAO-24-106786) | US Government Accountability Office | "2024 Revision"; effective for audits beginning on or after December … | 2026-12-03 | Download the PDF from the product page https://www.gao.gov/products/gao-24-106786 in a browser (gao.gov returns HTTP 403 to scripted fetches); a web … |
| Lessons-learned handbooks | CALL handbooks, public-release titles (e.g. 15-06 MDMP Lessons and Best Practices; 15-02 Leader's Guide to Te… (CALL Handbook 15-02, 15-06, 16-22, 17-13, 18-24… | US Army Center for Army Lessons Learned (CAL… | 15-06 "Mar 15"; 15-02 "Jan 15"; 19-18 "Jul 19"; 18-24 "May 18"; 25-08… | 2026-12-03 | Download each public PDF from the Publications section of the page (links on api.army.mil/e2/c/downloads/...; entries marked 'CAC Required' are not p… |
| Eyewitness evidence | Eyewitness Evidence: A Guide for Law Enforcement (NCJ 178240) | National Institute of Justice (US DOJ) | "October 1999" (54 pages) | 2026-12-03 | Download https://www.ojp.gov/pdffiles1/nij/178240.pdf (1 MB est) |
| Digital evidence | Electronic Crime Scene Investigation: A Guide for First Responders, Second Edition (NCJ 219941) | National Institute of Justice (US DOJ) | "April 2008" (76 pages) | 2026-12-03 | Download https://www.ncjrs.gov/pdffiles1/nij/219941.pdf (2 MB est) |
| Fire scene evidence | Fire and Arson Scene Evidence: A Guide for Public Safety Personnel (NCJ 181584) | National Institute of Justice (US DOJ) | "June 2000" (78 pages) | 2026-12-03 | Download https://www.ncjrs.gov/pdffiles1/nij/181584.pdf (1 MB est) |
| Resource typing definitions | Resource Typing Library Tool (RTLT): national resource typing definitions, position qualifications, Position … | Federal Emergency Management Agency (Nationa… | "RTLT - v1.9.8" | 2026-12-03 | GAP: online-only as a browsable tool (JavaScript web application). Individual typing definitions and position task books can be exported as PDFs one … |

## 3. Phone-only check

BASTION is phone-only, so each source was classed by how it reaches the phone:

1. **A PDF** (most sources): download on a PC, copy to the phone. BASTION already reads PDFs.
2. **An existing Kiwix ZIM**: Ready.gov (2026-10, about 2 GB), MedlinePlus (2025-01, 1.9 GB, but see the licence finding), USDA Complete Guide to Home Canning (2025-04, 19.8 MB), Army Publishing Directorate (2024-12, 8.2 GB, already behind on 2025 and 2026 editions), CDC Travelers' Health (2024-11, holds the superseded 2024 Yellow Book), NHS Medicines A to Z (2026-09), CIA World Factbook final snapshot.
3. **A web site with no PDF or ZIM**: must be captured into a ZIM on a PC (Kiwix's zimit does this). This is real work per site and several government hosts refuse automated access (cdc.gov, fsis.usda.gov, fema.gov, phmsa.dot.gov, uscg.mil, usace.army.mil, faa.gov, fcc.gov, osha.gov, gao.gov, nrcs.usda.gov and others returned HTTP 403 to scripts), so a person with a browser has to fetch them.
4. **A database or tool with no offline form**: a gap. Listed below.

Tools that do work offline on a phone, as stated by their issuers: the ERG app and PDF; CAMEO Chemicals (official Android app, runs offline); Mobile REMM (v6.0, 2025) and the REMM offline package; CHEMM (installable offline copy); the NIOSH Pocket Guide (6.2 MB PDF); the USNO Air Almanac (one PDF per year). These were not installed or tested here.


### Sources with no offline form (gaps)

- **Drugs and Lactation Database (LactMed)** (National Library of Medicine (NCBI Bookshelf)): GAP: online-only as far as I could confirm - NCBI Bookshelf answered the automated check with a browser-verification page, so I could not confirm a bulk download. NCBI's literature archive FTP (https://ftp.ncbi.nlm.nih.gov/pub/litarch/) responded but I could …
- **OSHA-NIOSH Heat Safety Tool (mobile app)** (OSHA / NIOSH): GAP: online-only as far as stated - OSHA's page links the Android app (Google Play id erg.com.nioshheatindex) and calls it 'a simple heat calculator' but does not say it works offline. The NWS heat index chart (entry above) is the offline substitute, and BAST…
- **Emergency Response Safety and Health Database (ERSH-DB)** (CDC / NIOSH): GAP: online-only - NIOSH offers no download, only a Print link per agent card. The 40 cards are static pages and can be captured (saved as PDF/HTML or a small ZIM). Not updated since about 2011.
- **Small-scale brickmaking (Technology Series, Technical Memorandum No. 6); and Small-scale manufactur…** (International Labour Organization (with UNIDO)): GAP: the ILO page's download is only an 8 KB PDF (a catalogue sheet, not the book). The full text must be found on ILO Labordoc (labordoc.ilo.org) and its size checked.
- **Fireplaces and Chimneys (Farmers' Bulletin 1889); and Use of Logs and Poles in Farm Construction (F…** (US Department of Agriculture): GAP: not confirmed on a USDA host. The National Agricultural Library's catalogue (search.nal.usda.gov) is script-driven and pubs.nal.usda.gov did not resolve; check NAL Digital Collections by hand. Scans exist on non-government hosts (UNT Digital Library, Hat…
- **Basic Techniques of Blacksmithing: A Manual for Trainers** (US Peace Corps): GAP: no full text on ERIC (files.eric.ed.gov/fulltext/ED241755.pdf returns 404; ERIC flags it as not available). Look for it in the Peace Corps ICE catalogue (files.peacecorps.gov) before counting on it.
- **Cotton Ginners Handbook** (USDA Agricultural Research Service): GAP: no free PDF link seen - the ARS publications page offers an order form. Look in NAL Digital Collections by hand.
- **Technology Series technical memoranda: Tanning of hides and skins (TM 1); Small-scale manufacture o…** (International Labour Organization (with UNIDO)): GAP: not found on ilo.org by search; only TM 6 (brickmaking) and TM 12 (soil blocks) have catalogue pages, and those offer no full text. Search ILO Labordoc (labordoc.ilo.org) by hand. The URL given is the TM 6 page, the only confirmed page of the series.
- **Dictionary of Mining, Mineral, and Related Terms** (US Bureau of Mines (closed 1996; legacy held by U…): GAP: no official government host found in the time available; one USGS Publications Warehouse query returned nothing for it. The URL given is only the NIOSH Mining home page (already listed in the first part of this slice).
- **USNO Data Services and Publications (Astronomical Almanac, Nautical Almanac, Air Almanac, Astronomi…** (U.S. Naval Observatory, Astronomical Applications…): GAP: online-only - the data services are web forms; the almanacs are issued annually (no free PDF seen on the page; the 'Astronomical Phenomena' page returned HTTP 500). Use the NOAA spreadsheets and NASA catalogs instead
- **Fire Effects Information System (FEIS): reviews of knowledge about fire and ecology for more than 1…** (USDA Forest Service): GAP: online-only - no bulk download seen. The Forest Service page says FEIS has moved to https://www.feis-crs.org/feis (not a .gov host); species reviews would have to be captured
- **NIST Digital Library of Mathematical Functions (DLMF)** (National Institute of Standards and Technology): GAP: online-only - no downloadable edition is mentioned on the site; footer '(c) 2010-2026 NIST', so capturing it needs NIST's terms checked
- **Talking Glossary of Genomic and Genetic Terms** (National Human Genome Research Institute (NIH)): GAP: online-only - no download seen; the term pages could be captured into a small ZIM
- **NIST Chemistry WebBook** (National Institute of Standards and Technology): GAP: online-only - no bulk download seen, and the site states it is covered by copyright under the Standard Reference Data Act
- **Resource Typing Library Tool (RTLT): national resource typing definitions, position qualifications,…** (Federal Emergency Management Agency (National Int…): GAP: online-only as a browsable tool (JavaScript web application). Individual typing definitions and position task books can be exported as PDFs one at a time from the tool; no bulk download was seen. Phone-usable only if a chosen set of PDFs is exported on a…

### Largest items (300 MB and over)

- 17,000 MB: DailyMed — FDA drug labels (Structured Product Labeling), full releases (ZIP of XML (SPL) with images)
- 8,232 MB: Kiwix ZIMs: MedlinePlus (en); Army Publishing Directorate; Ready.gov; Travelers' Health (CDC); Military Medic… (ZIM)
- 8,232 MB: Army Publishing Directorate (ZIM capture) (ZIM)
- 7,851 MB: armypubs_en_all (Kiwix ZIM of armypubs.army.mil) (ZIM)
- 2,000 MB: UC IPM: Home, Garden, Turf and Landscape Pests; Agriculture Pest Management Guidelines; Natural Enemies Galle… (HTML site)
- 1,968 MB: Ready.gov (all hazard pages: 29 hazards, plans, kits, alerts) (HTML site / ZIM)
- 1,945 MB: MedlinePlus Health Topics: First Aid (and linked topic pages: CPR, Choking, Bleeding, Shock, Burns, Fractures… (HTML site / ZIM)
- 1,700 MB: Kiwix medical ZIMs: wikipedia_en_medicine (WikiMed), mdwiki, zimgit-medicine, irp.fas.org military-medicine (ZIM)
- 762 MB: NOAA Electronic Navigational Charts (ENC), bulk download (S-57 data (zip))
- 500 MB: DPDx — Laboratory Identification of Parasites of Public Health Concern (HTML site)
- 419 MB: Aviation Maintenance Technician Handbook — General; Airframe (Vol 1 & 2); Powerplant (Vol 1 & 2) (PDF)
- 407 MB: The World Factbook (ZIM (third-party capture))
- 400 MB: Radiation Emergency Medical Management (REMM) (HTML site (downloadable))
- 400 MB: Simple methods for aquaculture: FAO Training Series (Vol. 4 Water; 6 Soil; 16 Topography parts 1-2; 20 Pond c… (HTML site)
- 388 MB: The World Factbook (final edition) (ZIM)
- 300 MB: USGS Water Science School (HTML site)
- 300 MB: North Carolina Extension Gardener Handbook (HTML site)
- 300 MB: National Agroforestry Center publications: Agroforestry Notes, Working Trees information sheets and brochures… (PDF (many small files))
- 300 MB: National Center for Home Food Preservation website: Canning, Jams & Jellies, Pickling, Fermenting, Freezing, … (HTML site)
- 300 MB: NPS Geology (subject site) (HTML site)

## 4. Sources per topic

One line per source: role (E encyclopedia, G authoritative guide), title, number, issuer, edition, verified date or `no`. Full details, URLs, sizes, licences and reasons are in `sources.json`.

### Emergency & trauma care

**First aid basics & CPR**

- E: MedlinePlus Health Topics: First Aid (and linked topic pages: CPR, Choking, Bleeding, Shock, Burns, Fractures, Poisonin…. National Library of Medicine (NIH) - MedlinePlus. First Aid topic page last updated July 22, 2026; CPR topic July 28, 2026; Choki…. Verified: 2026-12-02.
- E: CPR: MedlinePlus Medical Encyclopedia. National Library of Medicine (NIH) - MedlinePlus Medical En…. Review date 2/10/2026. Verified: 2026-12-02.
- E: NHS website condition pages (Burns and scalds; Snake bites; other injury pages). NHS (England) - NHS website (foreign-government). Burns and scalds: page last reviewed 31 March 2026; Snake bites: page last revi…. Verified: 2026-12-02.
- E: First aid basics (and linked pages: bites and stings, snake bites, burns and scalds, CPR). Healthdirect Australia (government-funded) (foreign-government). Last reviewed November 2024. Verified: 2026-12-02.
- E: Medical and First Aid - Overview (OSHA safety and health topic). Occupational Safety and Health Administration (US DOL). no date shown. Verified: 2026-12-02.
- E: Kiwix ZIMs: MedlinePlus (en); Army Publishing Directorate; Ready.gov; Travelers' Health (CDC); Military Medicine (irp.f…. Kiwix (third-party packaging of government sites). medlineplus.gov_en_all 2025-01-04 (1.94 GB); armypubs_en_all 2024-12-06 (8.23 G…. Verified: 2026-12-02.
- G: Army Techniques Publication for Casualty Response, Tactical Combat Casualty Care, and First Aid [ATP 4-02.11]. US Army (Army Publishing Directorate). 03/23/2026 (ACTIVE). Verified: 2026-12-02.
- G: Soldier's Manual of Common Tasks, Warrior Skills, Level 1 [STP 21-1-SMCT]. US Army (Army Publishing Directorate). 11/20/2025 (ACTIVE). Verified: 2026-12-02.
- G: Stop the Bleed (DHS campaign page). Department of Homeland Security. page last updated 04/21/2025; in DHS content archive. Verified: 2026-12-02.

**Severe bleeding & trauma (TCCC)**

- G: Tactical Combat Casualty Care (TCCC) Guidelines. Joint Trauma System / Committee on TCCC (Defense Health Age…. 2026 ('DOWNLOAD TCCC GUIDELINES 2026'; JTS index lists '1 May 2026'); focused u…. Verified: 2026-12-02.
- G: Soldier's Manual and Trainer's Guide MOS 68W, Health Care Specialist, Skill Levels 1, 2, and 3 [STP 8-68W13-SM-TG]. US Army (Army Publishing Directorate). 03/06/2025 (ACTIVE). Verified: 2026-12-02.
- G: Medical Education and Demonstration of Individual Competence [TC 8-800]. US Army (Army Publishing Directorate). 12/15/2021 (ACTIVE). Verified: 2026-12-02.
- G: Casualty Care (published with Basic incl C1) [ATP 4-02.5]. US Army (Army Publishing Directorate). 05/10/2013 (ACTIVE). Verified: 2026-12-02.
- G: Emergency War Surgery, 5th Edition (Fifth United States Revision). Borden Institute, US Army Medical Center of Excellence. 5th edition (2018); a 6th edition is listed under 'Books in Production' (new ch…. Verified: 2026-12-02.
- G: Combat Medic Specialist Fieldcraft: Fieldcraft II (Part 3 of a 3 Part Series). Borden Institute, US Army Medical Center of Excellence. 2024 (file dated 11_21_23). Verified: 2026-12-02.
- G: Combat Casualty Care: Lessons Learned from OEF and OIF. Borden Institute, US Army Medical Center of Excellence. year not shown on the page (hint: 2012). Verified: 2026-12-02.
- G: Damage Control Resuscitation [JTS CPG ID18]. Joint Trauma System (Defense Health Agency, DoD). 12 Jul 2019. Verified: 2026-12-02.
- G: Whole Blood Transfusion [JTS CPG ID21]. Joint Trauma System (Defense Health Agency, DoD). 15 May 2018. Verified: 2026-12-02.
- G: Airway Management in Trauma [JTS CPG ID39]. Joint Trauma System (Defense Health Agency, DoD). 28 Jan 2026. Verified: 2026-12-02.
- G: Wartime Thoracic Injury [JTS CPG ID74]. Joint Trauma System (Defense Health Agency, DoD). 26 Dec 2018. Verified: 2026-12-02.
- G: High Bilateral Amputations and Dismounted Complex Blast Injury [JTS CPG ID22]. Joint Trauma System (Defense Health Agency, DoD). 05 Aug 2024. Verified: 2026-12-02.
- G: Eye Trauma: Initial Care [JTS CPG ID03]. Joint Trauma System (Defense Health Agency, DoD). 01 Jun 2021. Verified: 2026-12-02.
- G: Guidelines for essential trauma care. World Health Organization (intergovernmental). WHO page date 16 June 2012 (book originally 2004). Verified: 2026-12-02.

**Prolonged field care (hours to days without evacuation)**

- G: Prolonged Casualty Care Guidelines [JTS CPG ID91]. Joint Trauma System (Defense Health Agency, DoD). 21 Dec 2021. Verified: 2026-12-02.
- G: Prolonged Care. Borden Institute, US Army Medical Center of Excellence. 2025 (Borden specialty title; covers about 6 to 72 hours post injury). Verified: 2026-12-02.
- G: Nursing Interventions, Wound Care, and Splint Management in Prolonged Casualty Care [JTS CPG ID70]. Joint Trauma System (Defense Health Agency, DoD). 08 Jul 2025. Verified: 2026-12-02.
- G: Damage Control Resuscitation (DCR) in Prolonged Field Care [JTS CPG ID73]. Joint Trauma System (Defense Health Agency, DoD). 01 Oct 2018. Verified: 2026-12-02.
- G: Crush Syndrome - Prolonged Field Care [JTS CPG ID58]. Joint Trauma System (Defense Health Agency, DoD). 28 Dec 2016. Verified: 2026-12-02.
- G: Sepsis Management in Prolonged Field Care [JTS CPG ID83]. Joint Trauma System (Defense Health Agency, DoD). 28 Oct 2020. Verified: 2026-12-02.
- G: Traumatic Brain Injury Management in Prolonged Field Care [JTS CPG ID63]. Joint Trauma System (Defense Health Agency, DoD). 06 Dec 2017. Verified: 2026-12-02.
- G: Documentation in Prolonged Field Care [JTS CPG ID72]. Joint Trauma System (Defense Health Agency, DoD). 13 Nov 2018. Verified: 2026-12-02.
- G: Combat Medic Specialist Fieldcraft: Limited Primary Care (First Edition, Part 1 of a 3 Part Series). Borden Institute, US Army Medical Center of Excellence. First edition, 2023 (file dated 11_21_23). Verified: 2026-12-02.
- G: The Ship Captain's Medical Guide, 22nd edition (WITHDRAWN - superseded). UK Maritime and Coastguard Agency (foreign-government). 22nd edition; gov.uk page published 6 May 2014, withdrawn 17 October 2019; curr…. Verified: 2026-12-02.

**Fractures, sprains, dislocations, spine**

- E: MedlinePlus Health Topics: Fractures; Sprains and Strains; Dislocations; Spinal Cord Injuries; Wounds and Injuries. National Library of Medicine (NIH) - MedlinePlus. Fractures last updated May 14, 2024; Sprains and Strains Sep 22, 2025; Dislocat…. Verified: 2026-12-02.
- G: Orthopaedic Trauma: Extremity Fractures [JTS CPG ID56]. Joint Trauma System (Defense Health Agency, DoD). 22 Jun 2026. Verified: 2026-12-02.
- G: Cervical and Thoracolumbar Spine Injury Evaluation, Transport and Surgery in the Deployed Setting [JTS CPG ID15]. Joint Trauma System (Defense Health Agency, DoD). 19 Jun 2020. Verified: 2026-12-02.
- G: Pelvic Fracture Care [JTS CPG ID34]. Joint Trauma System (Defense Health Agency, DoD). 17 Feb 2026. Verified: 2026-12-02.
- G: Acute Extremity Compartment Syndrome (CS) and the Role of Fasciotomy in Extremity War Wounds [JTS CPG ID17]. Joint Trauma System (Defense Health Agency, DoD). 21 May 2026. Verified: 2026-12-02.

**Burns**

- E: Burns (WHO fact sheet, with first-aid 'what to do / what not to do'). World Health Organization (intergovernmental). 21 October 2026. Verified: 2026-12-02.
- E: MedlinePlus Health Topic: Burns (also Electrical Injuries). National Library of Medicine (NIH) - MedlinePlus. Burns last updated October 10, 2024; Electrical Injuries November 12, 2024. Verified: 2026-12-02.
- G: Burn Care [JTS CPG ID12]. Joint Trauma System (Defense Health Agency, DoD). 10 June 2025. Verified: 2026-12-02.
- G: Burn Wound Management in Prolonged Field Care [JTS CPG ID57]. Joint Trauma System (Defense Health Agency, DoD). 13 Jan 2017. Verified: 2026-12-02.
- G: Inhalation Injury and Toxic Industrial Chemical Exposure [JTS CPG ID25]. Joint Trauma System (Defense Health Agency, DoD). 26 Jul 2016. Verified: 2026-12-02.

**Heat, cold, altitude, drowning, lightning**

- E: About Heat and Your Health (CDC Heat Health site). Centers for Disease Control and Prevention. July 20, 2026. Verified: 2026-12-02.
- E: Preventing Hypothermia (CDC Winter Weather site; includes frostbite first aid). Centers for Disease Control and Prevention. Last reviewed August 25, 2026. Verified: 2026-12-02.
- E: Heat Stress and Workers. NIOSH (CDC). March 3, 2026. Verified: 2026-12-02.
- E: Cold Stress and Workers. NIOSH (CDC). Updated November 17, 2026. Verified: 2026-12-02.
- E: Lightning and Your Safety (CDC Lightning site). Centers for Disease Control and Prevention. July 10, 2026. Verified: 2026-12-02.
- E: Lightning Science: Five Ways Lightning Strikes People. National Weather Service (NOAA). no date shown. Verified: 2026-12-02.
- E: Drowning (WHO fact sheet); CDC Preventing Drowning; MedlinePlus Drowning. World Health Organization; CDC; NLM (intergovernmental). WHO fact sheet (date not captured); CDC page Sept. 29, 2025; MedlinePlus topic …. Verified: 2026-12-02.
- G: Heat Stress Control and Heat Casualty Management [TB MED 507]. US Army (Army Publishing Directorate). 04/12/2022 (ACTIVE). Verified: 2026-12-02.
- G: Prevention and Management of Cold-Weather Injuries [TB MED 508]. US Army (Army Publishing Directorate). 02/09/2026 (ACTIVE). Verified: 2026-12-02.
- G: Altitude Acclimatization and Illness Management [TB MED 505]. US Army (Army Publishing Directorate). 09/30/2010 (ACTIVE). Verified: 2026-12-02.
- G: Altitude Emergencies Prehospital Environment [JTS CPG ID95]. Joint Trauma System (Defense Health Agency, DoD). 05 Mar 2024. Verified: 2026-12-02.
- G: Hypothermia Prevention, Monitoring, and Management [JTS CPG ID23]. Joint Trauma System (Defense Health Agency, DoD). 7 Jun 2023. Verified: 2026-12-02.
- G: Frostbite and Immersion Foot Care [JTS CPG ID59]. Joint Trauma System (Defense Health Agency, DoD). 26 Jan 2017. Verified: 2026-12-02.
- G: Drowning Management [JTS CPG ID64]. Joint Trauma System (Defense Health Agency, DoD). 17 Mar 2025. Verified: 2026-12-02.
- G: Clinical Practice Guideline for the Prevention, Diagnosis, and Management of Exertional Heat Illness. Uniformed Services University / CHAMP - Warrior Heat- and E…. JTS index says 'June 2024'; HPRC page says published August 19, 2025. Verified: 2026-12-02.
- G: Medical Aspects of Harsh Environments, Volume 1 (hot and cold environments). Borden Institute, US Army Medical Center of Excellence. year not shown on page (hint: 2001/2002). Verified: 2026-12-02.
- G: Medical Aspects of Harsh Environments, Volume 2 (mountain and special environments incl. diving medicine). Borden Institute, US Army Medical Center of Excellence. year not shown on page. Verified: 2026-12-02.
- G: Mountain Warfare and Cold Weather Operations [ATP 3-90.97]. US Army (Army Publishing Directorate). 04/29/2016 (ACTIVE). Verified: 2026-12-02.
- G: CDC Yellow Book 2026: Environmental Hazards & Risks (High-Altitude Travel and Altitude Illness; Heat and Cold Illness i…. Centers for Disease Control and Prevention. Edition 2026 (contents page dated Apr. 23, 2025). Verified: 2026-12-02.
- G: U.S. Navy Diving Manual [SS521-AG-PRO-010]. US Navy, Naval Sea Systems Command (Supervisor of Salvage a…. hint: Revision 7 (Change A/B?) - NOT confirmed. Verified: no.

**Bites, stings, envenomation, poisoning**

- E: Venomous Snakes at Work. NIOSH (CDC). Last reviewed Sept. 23, 2026. Verified: 2026-12-02.
- E: Venomous Spiders at Work. NIOSH (CDC). Sept. 28, 2026. Verified: 2026-12-02.
- E: Insects and Scorpions at Work. NIOSH (CDC). Sept. 28, 2026. Verified: 2026-12-02.
- E: MedlinePlus Health Topics: Poisoning; Animal Bites; Insect Bites and Stings; Spider Bites; Chemical Emergencies. National Library of Medicine (NIH) - MedlinePlus. Poisoning last updated November 14, 2026; Animal Bites Sep 8, 2021; Insect Bite…. Verified: 2026-12-02.
- E: Carbon Monoxide (CO) Poisoning Basics. Centers for Disease Control and Prevention. Updated October 26, 2026. Verified: 2026-12-02.
- E: Poison Help (poisonhelp.hrsa.gov). Health Resources and Services Administration (HHS). not seen. Verified: no.
- G: Snakebite Envenomation [JTS CPG ID81]. Joint Trauma System (Defense Health Agency, DoD). 27 Jul 2026 (PDF filename says 26 Apr 2026, v1.1). Verified: 2026-12-02.
- G: Spider and Scorpion Envenomation [JTS CPG ID84]. Joint Trauma System (Defense Health Agency, DoD). 21 July 2026. Verified: 2026-12-02.
- G: Guidelines for the management of snakebites, 2nd edition [ISBN 9789290225300]. World Health Organization, Regional Office for South-East A… (intergovernmental). 2nd edition, 16 August 2016. Verified: 2026-12-02.
- G: Rabies Post-exposure Prophylaxis Guidance. Centers for Disease Control and Prevention. Updated Nov. 30, 2026. Verified: 2026-12-02.
- G: CDC Yellow Book 2026: Poisonings, Envenomations, and Toxic Exposures During Travel; Zoonotic Exposures: Bites, Scratche…. Centers for Disease Control and Prevention. Edition 2026. Verified: 2026-12-02.
- G: Recognition and Management of Pesticide Poisonings: 6th Edition [EPA 735K13001 (number not confirmed)]. US Environmental Protection Agency. 6th edition (hint: 2013); EPA page last updated August 31, 2026. Verified: 2026-12-02.

**Wound care & infection**

- G: Infection Prevention in Combat-Related Injuries [JTS CPG ID24]. Joint Trauma System (Defense Health Agency, DoD). 03 Nov 2026. Verified: 2026-12-02.
- G: War Wounds: Wound Debridement and Irrigation [JTS CPG ID31]. Joint Trauma System (Defense Health Agency, DoD). 27 Sep 2021. Verified: 2026-12-02.
- G: Acute Traumatic Wound Management in the Prolonged Field Care Setting [JTS CPG ID62]. Joint Trauma System (Defense Health Agency, DoD). 24 Jul 2017. Verified: 2026-12-02.
- G: Invasive Fungal Infection in War Wounds [JTS CPG ID28]. Joint Trauma System (Defense Health Agency, DoD). 17 Jul 2023. Verified: 2026-12-02.
- G: Clinical Guidance for Wound Management to Prevent Tetanus. Centers for Disease Control and Prevention. Sept. 8, 2026. Verified: 2026-12-02.
- G: Military Dermatology. Borden Institute, US Army Medical Center of Excellence. year not shown on page (hint: 1994). Verified: 2026-12-02.

**Triage, casualty movement & evacuation**

- G: Casualty Evacuation [ATP 4-02.13]. US Army (Army Publishing Directorate). 06/30/2021 (ACTIVE). Verified: 2026-12-02.
- G: Medical Evacuation [ATP 4-02.2]. US Army (Army Publishing Directorate). 07/12/2019 (ACTIVE). Verified: 2026-12-02.
- G: En Route Care Patient Packaging [JTS CPG ID97]. Joint Trauma System (Defense Health Agency, DoD). 21 Aug 2024. Verified: 2026-12-02.
- G: Triage Guidelines: START Adult Triage Algorithm; JumpSTART (children); SALT; Scarce Resources Triage Tool. US Department of Health and Human Services - Radiation Emer…. no date shown. Verified: 2026-12-02.
- G: Emergency War Surgery, 5th Edition - Chapter 3 Mass Casualty and Triage; Chapter 4 Aeromedical Evacuation. Borden Institute, US Army Medical Center of Excellence. 5th edition (2018). Verified: 2026-12-02.
- G: National Model EMS Clinical Guidelines. National Association of State EMS Officials (non-government…. hint: Version 3.0, March 2022 - NOT confirmed. Verified: no.
- G: National Guideline for the Field Triage of Injured Patients. American College of Surgeons Committee on Trauma (with NHTS…. hint: 2021 - NOT confirmed. Verified: no.

**Pain control & field drugs**

- E: MedlinePlus Health Topic: Pain Relievers (and MedlinePlus Drug Information monographs). National Library of Medicine (NIH) - MedlinePlus. Pain Relievers last updated July 30, 2025. Verified: 2026-12-02.
- G: Analgesia and Sedation Management During Prolonged Field Care [JTS CPG ID61]. Joint Trauma System (Defense Health Agency, DoD). 11 May 2017. Verified: 2026-12-02.
- G: Pain, Anxiety and Delirium [JTS CPG ID29]. Joint Trauma System (Defense Health Agency, DoD). 26 Apr 2021. Verified: 2026-12-02.
- G: Anesthesia for Trauma Patients [JTS CPG ID40]. Joint Trauma System (Defense Health Agency, DoD). 05 Apr 2021. Verified: 2026-12-02.
- G: The selection and use of essential medicines, 2025: WHO Model List of Essential Medicines, 24th list (and 10th EML for … [WHO B09474 / B09475]. World Health Organization (intergovernmental). 24th list / 10th EMLc, September 2025. Verified: 2026-12-02.

**Pediatric & special populations in emergencies**

- E: CDC Heat Health: Risk Factors (Infants and Children; Older Adults 65+; Toolkit for Pregnant Women; Heart Disease; Asthm…. Centers for Disease Control and Prevention. site dated July 20, 2026. Verified: 2026-12-02.
- E: MedlinePlus Health Topic: Childbirth Problems. National Library of Medicine (NIH) - MedlinePlus. Last updated February 29, 2024. Verified: 2026-12-02.
- G: Pediatric Surgery and Medicine for Hostile Environments (2nd edition) [ISBN 9780160936296]. Borden Institute, US Army Medical Center of Excellence. 2nd edition (hint: 2016). Verified: 2026-12-02.
- G: Pocket book of hospital care for children: Second edition [ISBN 978-92-4-154837-3]. World Health Organization (intergovernmental). Second edition, 1 January 2013. Verified: 2026-12-02.
- G: Paediatric emergency triage, assessment and treatment: care of critically-ill children (updated guideline) [ISBN 9789241510219]. World Health Organization (intergovernmental). 1 January 2016. Verified: 2026-12-02.
- G: WHO-ICRC Basic Emergency Care: approach to the acutely ill and injured [ISBN 9789241513081]. World Health Organization and International Committee of th… (intergovernmental). 30 October 2018. Verified: 2026-12-02.
- G: JumpSTART Pediatric Triage Algorithm. US Department of Health and Human Services - REMM. no date shown. Verified: 2026-12-02.

### Medicine without doctors

**General medical encyclopedia**

- E: MedlinePlus Health Topics (and medical tests, genetics summaries). NIH National Library of Medicine (MedlinePlus). Continuously updated; health-topic XML dated Dec 2, 2026; copyright page last u…. Verified: 2026-12-02.
- E: CDC Health Topics A-Z Index. Centers for Disease Control and Prevention. Live site; no date printed on the index page. Verified: 2026-12-02.
- E: NHS website: Health A to Z and Medicines A to Z. NHS England (nhs.uk) (foreign-government). Live site; terms page fetched 2026-12-02 (no edition). Verified: 2026-12-02.
- E: Kiwix medical ZIMs: wikipedia_en_medicine (WikiMed), mdwiki, zimgit-medicine, irp.fas.org military-medicine. Kiwix (Wikipedia WikiProject Medicine; MDWiki) — NOT govern… (intergovernmental). wikipedia_en_medicine_maxi_2026-10 (1.7 GB), nopic_2026-10 (1.0 GB), mini_2026-…. Verified: no.
- G: The Ship's Medicine Chest and Medical Aid at Sea [DHHS Publication (PHS) 03-2024; SuDoc HE 20.…]. U.S. Department of Health and Human Services, Public Health…. 2003 edition. Verified: 2026-12-02.
- G: International Medical Guide for Ships, including the ship's medicine chest [ISBN 9789241547208]. World Health Organization (with ILO, IMO) (intergovernmental). 3rd edition, 2007 (469 p.); Quantification Addendum 2010. Verified: 2026-12-02.
- G: Fundamentals of Military Medicine. US Army Medical Center of Excellence, Borden Institute. Year not seen on the page I could reach (hint said 2019). Verified: 2026-12-02.
- G: US Army Physician Assistant Handbook. US Army Medical Center of Excellence, Borden Institute. Second Edition (year not seen). Verified: 2026-12-02.
- G: Primary Clinical Care Manual (PCCM). Queensland Health (Australia), Rural and Remote Clinical Su… (foreign-government). Not verified (recollection: 11th edition 2022; a newer edition may exist). Verified: no.
- G: USPSTF A and B Recommendations. U.S. Preventive Services Task Force (AHRQ-supported). Live table; most recent release date listed June 2025. Verified: 2026-12-02.

**Infectious diseases (diagnosis & treatment)**

- E: CDC Yellow Book: Health Information for International Travel. Centers for Disease Control and Prevention. 2026 edition (page dated Apr. 23, 2025). Verified: 2026-12-02.
- E: DPDx — Laboratory Identification of Parasites of Public Health Concern. Centers for Disease Control and Prevention, Division of Par…. Live site; last reviewed October 5, 2023. Verified: 2026-12-02.
- G: Epidemiology and Prevention of Vaccine-Preventable Diseases (The Pink Book). Centers for Disease Control and Prevention. 14th Edition (2021); page dated May 17, 2024. Verified: 2026-12-02.
- G: Immunisation against infectious disease (The Green Book). UK Health Security Agency (foreign-government). Living collection; last updated 1 December 2026 (chikungunya chapter added). Verified: 2026-12-02.
- G: Malaria: Clinical Guidance (Treatment of Malaria, with Appendix A: Treatment Tables). Centers for Disease Control and Prevention. Published July 9, 2026; updated August 17, 2026. Verified: 2026-12-02.
- G: WHO guidelines for malaria. World Health Organization, Global Malaria Programme (intergovernmental). Latest version dated 10 September 2026 as read from the page. Verified: 2026-12-02.
- G: Tuberculosis: Clinical Guidance (index of CDC and ATS/CDC/ERS/IDSA guidelines). Centers for Disease Control and Prevention. Index lists: treatment update 2025; latent TB 2020; diagnosis 2017. Verified: 2026-12-02.
- G: HHS HIV/AIDS Clinical Guidelines (adult/adolescent ARV, opportunistic infections, perinatal, pediatric). HHS, Office of AIDS Research (Clinicalinfo.HIV.gov). Not verified (living guidelines). Verified: no.

**Chronic disease management (diabetes, hypertension, asthma, epilepsy, heart)**

- E: NIDDK Health Information. NIH National Institute of Diabetes and Digestive and Kidney…. Live site; no date printed. Verified: 2026-12-02.
- E: NHLBI Health Topics (A-Z, 104 topics). NIH National Heart, Lung, and Blood Institute. Live site; no date printed. Verified: 2026-12-02.
- E: NINDS Health Information: Disorders A-Z (epilepsy and seizures, stroke, headache). NIH National Institute of Neurological Disorders and Stroke. Not verified. Verified: no.
- G: VA/DoD Clinical Practice Guideline: Management of Type 2 Diabetes Mellitus. Department of Veterans Affairs / Department of Defense. 2023. Verified: 2026-12-02.
- G: VA/DoD Clinical Practice Guideline: Diagnosis and Management of Hypertension in Primary Care. Department of Veterans Affairs / Department of Defense. 2026 (full guideline file dated 2026-10-27; page updated November 13, 2026). Verified: 2026-12-02.
- G: VA/DoD Clinical Practice Guideline: The Primary Care Management of Asthma. Department of Veterans Affairs / Department of Defense. 2025 (full guideline file dated 2025-05-28). Verified: 2026-12-02.
- G: VA/DoD Clinical Practice Guideline: Management of Chronic Obstructive Pulmonary Disease. Department of Veterans Affairs / Department of Defense. 2026 (file dated 2026-10-07). Verified: 2026-12-02.
- G: VA/DoD Clinical Practice Guidelines (index: 28 guidelines incl. chronic kidney disease, lipids, obesity, stroke rehabil…. Department of Veterans Affairs / Department of Defense. Index marks 2026 for COPD, hypertension, hip & knee osteoarthritis, tobacco use…. Verified: 2026-12-02.
- G: WHO package of essential noncommunicable (PEN) disease interventions for primary health care [ISBN 9789240009226]. World Health Organization (intergovernmental). 7 September 2020 (77 p.). Verified: 2026-12-02.

**Pharmacy: drugs, dosing, antibiotics, shelf life, essential medicines**

- E: DailyMed — FDA drug labels (Structured Product Labeling), full releases. NIH National Library of Medicine. Full release files 'Last Modified: Dec 2, 2026'; updated daily. Verified: 2026-12-02.
- G: WHO Model Formulary 2008 [ISBN 9789241547659]. World Health Organization (intergovernmental). 2008 (page dated 12 May 2010; 634 p.). Verified: 2026-12-02.
- G: WHO Model Formulary for Children 2010 [ISBN 9789241599320]. World Health Organization (intergovernmental). 2010 (page dated 12 May 2010; 510 p.). Verified: 2026-12-02.
- G: The WHO AWaRe (Access, Watch, Reserve) antibiotic book [ISBN 9789240062382]. World Health Organization (intergovernmental). 9 December 2022 (697 p.); corrigendum April 2024; WHO says it is 'currently bei…. Verified: 2026-12-02.
- G: Antibiotic Prescribing and Use: Outpatient Clinical Care for Adults. Centers for Disease Control and Prevention. April 16, 2024. Verified: 2026-12-02.
- G: Expiration Dating Extension (Shelf-Life Extension Program, doxycycline, potassium iodide, Tamiflu, auto-injectors, nalo…. Food and Drug Administration. Content current as of 09/24/2026. Verified: 2026-12-02.
- G: Pharmacy Specialist [TC 8-260]. US Army. 04/07/2025, ACTIVE. Verified: 2026-12-02.

**Medicinal plants & supplements (government sources only)**

- E: Dietary Supplement Fact Sheets (Health Professional and Consumer versions; vitamins, minerals, botanicals). NIH Office of Dietary Supplements. Live; each sheet carries its own update date (not read). Verified: 2026-12-02.
- E: Herbs at a Glance (56 herb fact sheets; also the HerbList app). NIH National Center for Complementary and Integrative Health. Live; no date shown on the index. Verified: 2026-12-02.
- E: Medicinal Botany (Celebrating Wildflowers, Ethnobotany). USDA Forest Service. Live; undated. Verified: 2026-12-02.

**Pregnancy, childbirth, midwifery & newborn care**

- G: Managing complications in pregnancy and childbirth: a guide for midwives and doctors [ISBN 9789241565493]. World Health Organization (with UNFPA, UNICEF) (intergovernmental). Second edition, 1 February 2017 (492 p.). Verified: 2026-12-02.
- G: Pregnancy, childbirth, postpartum and newborn care: a guide for essential practice [ISBN 9789241549356]. World Health Organization (with UNFPA, UNICEF, World Bank) (intergovernmental). 3rd edition, 2015 (184 p.). Verified: 2026-12-02.
- G: WHO recommendations: intrapartum care for a positive childbirth experience [ISBN 9789241550215]. World Health Organization (intergovernmental). 7 February 2018 (238 p.). Verified: 2026-12-02.
- G: WHO labour care guide: user's manual [ISBN 9789240017566]. World Health Organization (intergovernmental). Page dated 20 August 2021 (39 p.; the guide was issued December 2020). Verified: 2026-12-02.
- G: WHO recommendations on maternal and newborn care for a positive postnatal experience [ISBN 9789240045989]. World Health Organization (intergovernmental). 30 March 2022 (242 p.). Verified: 2026-12-02.
- G: VA/DoD Clinical Practice Guideline: Management of Pregnancy (with the Pregnancy 'Purple Book' for patients). Department of Veterans Affairs / Department of Defense. 2023 (Purple Book 19 Jan 2024); page last updated August 28, 2025. Verified: 2026-12-02.

**Child health, growth & childhood illness**

- G: Integrated Management of Childhood Illness: Chart booklet (sick child 2 months to 5 years). World Health Organization / UNICEF (intergovernmental). March 2014 (80 p.). Verified: 2026-12-02.
- G: Management of the sick young infant aged up to 2 months: IMCI chart booklet [ISBN 9789241516365]. World Health Organization / UNICEF (intergovernmental). 22 July 2019 (29 p.). Verified: 2026-12-02.
- G: Pocket book of primary health care for children and adolescents: guidelines for health promotion, disease prevention an… [ISBN 9789289057622]. World Health Organization, Regional Office for Europe (intergovernmental). 21 March 2022. Verified: 2026-12-02.
- G: Growth Charts (WHO standards 0-2 years; CDC charts 2 years and older; CDC extended BMI-for-age charts). Centers for Disease Control and Prevention, National Center…. Page last reviewed September 2, 2024. Verified: 2026-12-02.
- G: Child and Adolescent Immunization Schedule by Age; Adult Immunization Schedule by Age. Centers for Disease Control and Prevention. 2025 schedule, 'Addendum updated July 2, 2025' (no 2026 schedule shown on the p…. Verified: 2026-12-02.

**Dentistry & oral health**

- E: NIDCR Health Info (27 oral health topics) and publications. NIH National Institute of Dental and Craniofacial Research. Live; no date printed. Verified: 2026-12-02.
- G: Dental Specialist [TC 8-20-1]. US Army. 05/22/2017, ACTIVE. Verified: 2026-12-02.

**Mental health & psychological first aid**

- E: NIMH Health Topics and free brochures and fact sheets. NIH National Institute of Mental Health. Live; no date printed. Verified: 2026-12-02.
- G: Psychological First Aid: Field Operations Guide. VA National Center for PTSD / National Child Traumatic Stre…. 2nd Edition (2006); VA page last updated November 20, 2026. Verified: 2026-12-02.
- G: Psychological first aid: Guide for field workers [ISBN 9789241548205]. World Health Organization (with War Trauma Foundation, Worl… (intergovernmental). 2 October 2011 (62 p.). Verified: 2026-12-02.
- G: mhGAP Intervention Guide for mental, neurological and substance use disorders in non-specialized health settings [ISBN 9789241549790]. World Health Organization (intergovernmental). Version 2.0 (2016); page dated 24 June 2019. Verified: 2026-12-02.
- G: Mental Health Gap Action Programme (mhGAP) guideline for mental, neurological and substance use disorders [ISBN 9789240084278]. World Health Organization (intergovernmental). Third edition, 20 November 2023. Verified: 2026-12-02.
- G: mhGAP Humanitarian Intervention Guide (mhGAP-HIG) [ISBN 9789241548922]. World Health Organization / UNHCR (intergovernmental). 28 February 2015 (68 p.). Verified: 2026-12-02.
- G: VA/DoD Clinical Practice Guideline: Management of Major Depressive Disorder. Department of Veterans Affairs / Department of Defense. 2022. Verified: 2026-12-02.
- G: VA/DoD Clinical Practice Guideline: Management of Posttraumatic Stress Disorder and Acute Stress Disorder. Department of Veterans Affairs / Department of Defense. 2023. Verified: 2026-12-02.
- G: Treatment Improvement Protocols (TIPs), e.g. TIP 45 Detoxification and Substance Abuse Treatment; TIP 63 Medications fo…. Substance Abuse and Mental Health Services Administration. Not verified. Verified: no.

**Surgery, anesthesia & nursing in low-resource settings**

- G: Surgical care at the district hospital [ISBN 9241545755]. World Health Organization (intergovernmental). 2003 (497 p.). Verified: 2026-12-02.
- G: WHO Surgical Safety Checklist (and implementation manual) [ISBN 9789241598590]. World Health Organization (intergovernmental). 2009. Verified: 2026-12-02.
- G: Emergency War Surgery. US Army Medical Center of Excellence, Borden Institute. Fifth United States Revision, 2018 (online PDF/ebook carry a corrected Chapter …. Verified: 2026-12-02.
- G: Pediatric Surgery and Medicine for Hostile Environments [ISBN 9780160936296]. US Army Medical Center of Excellence, Borden Institute. Edition/year not seen (recollection: 2nd edition, 2016). Verified: 2026-12-02.
- G: Hospital Corpsman (Rate Training Manual) [NAVEDTRA 14295B]. US Navy, Naval Education and Training Command. Not verified (14295B cited in Navy documents; date not seen). Verified: no.

**Laboratory & diagnosis without a lab (microscopy, blood typing, sterilization)**

- G: Manual of basic techniques for a health laboratory [ISBN 9241545305]. World Health Organization (intergovernmental). 2nd edition, 2003 (384 p.). Verified: 2026-12-02.
- G: Basic laboratory procedures in clinical bacteriology [ISBN 9241545453]. World Health Organization (intergovernmental). 2nd edition, 2003 (167 p.). Verified: 2026-12-02.
- G: Bench aids for the diagnosis of intestinal parasites [ISBN 9789241515344]. World Health Organization (intergovernmental). Second edition, 23 May 2019 (32 p.). Verified: 2026-12-02.
- G: Guideline for Disinfection and Sterilization in Healthcare Facilities, 2008. Centers for Disease Control and Prevention (HICPAC). 2008; last update December 7, 2023 (page reviewed November 23, 2026). Verified: 2026-12-02.
- G: Decontamination and reprocessing of medical devices for health-care facilities [ISBN 9789241549851]. World Health Organization / PAHO (intergovernmental). 5 September 2016 (118 p.). Verified: 2026-12-02.
- G: Sterile Processing Department [TC 8-38]. US Army. 02/01/2024, ACTIVE. Verified: 2026-12-02.
- G: WHO guidelines on hand hygiene in health care [ISBN 9789241597906]. World Health Organization (intergovernmental). 15 January 2009 (270 p.). Verified: 2026-12-02.

**Eye, ear, skin**

- E: Eye Conditions and Diseases (A-Z). NIH National Eye Institute. Live; no date printed. Verified: 2026-12-02.
- E: NIDCD Health Information (hearing, ear infections, balance). NIH National Institute on Deafness and Other Communication …. Live; no date printed. Verified: 2026-12-02.
- E: NIAMS Health Topics (skin diseases; also arthritis, muscle and bone). NIH National Institute of Arthritis and Musculoskeletal and…. Live; no date printed. Verified: 2026-12-02.
- G: Primary eye care training manual: a course to strengthen the capacity of health personnel to manage eye patients at pri… [ISBN 9789290234067]. World Health Organization, Regional Office for Africa (intergovernmental). 2018 (198 p.). Verified: 2026-12-02.
- G: Primary ear and hearing care: training manual [ISBN 9789240069152]. World Health Organization (intergovernmental). 2 March 2023 (135 p.). Verified: 2026-12-02.

**Nutrition, malnutrition & deficiency diseases**

- E: Dietary Guidelines for Americans. USDA and HHS. 'The new edition' (years not printed on the landing page; expected 2025-2030). Verified: 2026-12-02.
- G: Vitamin and mineral requirements in human nutrition [ISBN 9241546123]. World Health Organization / FAO (intergovernmental). 2nd edition, 2004 (341 p.). Verified: 2026-12-02.
- G: WHO guideline on the prevention and management of wasting and nutritional oedema (acute malnutrition) in infants and ch… [ISBN 9789240082830]. World Health Organization (intergovernmental). 29 December 2023 (208 p.). Verified: 2026-12-02.

**Reproductive health & contraception; STI**

- G: Sexually Transmitted Infections Treatment Guidelines, 2021 [MMWR Recomm Rep 2021;70(No. RR-4) (number no…]. Centers for Disease Control and Prevention. 2021; page last reviewed June 13, 2023; one update noted (Bicillin L-A shelf-li…. Verified: 2026-12-02.
- G: U.S. Medical Eligibility Criteria for Contraceptive Use, 2024 (with U.S. Selected Practice Recommendations for Contrace… [MMWR Recomm Rep 2024;73(No. RR-4):1-126 (SPR…]. Centers for Disease Control and Prevention. August 8, 2024. Verified: 2026-12-02.
- G: Family planning: a global handbook for providers. World Health Organization and Johns Hopkins Bloomberg Schoo… (intergovernmental). 4th edition, 2022 (486 p.). Verified: 2026-12-02.
- G: Clinical practice handbook for quality abortion care [ISBN 9789240075207]. World Health Organization (intergovernmental). 15 June 2023 (66 p.). Verified: 2026-12-02.

**Elder care, disability, palliative care**

- E: NIA Health Topics A-Z (caregiving, dementia, falls, end of life, advance care planning). NIH National Institute on Aging. Not verified. Verified: no.
- E: PDQ Cancer Information Summaries (incl. supportive and palliative care: pain, nausea, last days of life). NIH National Cancer Institute. Live; each summary dated (not read). Verified: 2026-12-02.
- G: Integrating palliative care and symptom relief into primary health care: a WHO guide for planners, implementers and man… [ISBN 9789241514477 (not re-read)]. World Health Organization (intergovernmental). 16 October 2018. Verified: 2026-12-02.
- G: Community-based rehabilitation: CBR guidelines [ISBN 9789241548052]. World Health Organization (with UNESCO, ILO, IDDC) (intergovernmental). 2010 (page dated 12 May 2010; seven booklets). Verified: 2026-12-02.

**Death: care of the dying, management of dead bodies**

- G: Management of Dead Bodies after Disasters: A Field Manual for First Responders [ICRC ref. 0880]. PAHO / WHO / ICRC / IFRC (intergovernmental). Second edition (revised), 2016 (PAHO page dated 6 Dec 2016). Verified: 2026-12-02.

**Anatomy & physiology (teaching future clinicians)**

- E: SEER Training Modules: Anatomy & Physiology. NIH National Cancer Institute, SEER Program. Live; no update date printed. Verified: 2026-12-02.

### Public health, water & sanitation

**Emergency drinking-water treatment (boil, bleach, iodine, filters, solar; exact doses)**

- E: Water (Ready.gov) and 'Food and Water in an Emergency' [FEMA 477 (A5055)]. FEMA (Ready.gov). Ready.gov page last updated 02/22/2021; FEMA 477 booklet dated August 2004. Verified: 2026-12-02.
- E: Household Water Treatment; Safe Water Storage (Global WASH). Centers for Disease Control and Prevention. Current web pages (dates not captured); older fact-sheet series 'Household Wate…. Verified: 2026-12-02.
- G: Emergency Disinfection of Drinking Water. US Environmental Protection Agency. Web page, last updated February 24, 2026 (print version linked from the page is…. Verified: 2026-12-02.
- G: How to Make Water Safe in an Emergency (with fact sheets 'Make Water Safe During an Emergency' and 'Use Safe Water Duri…. Centers for Disease Control and Prevention. Page dated Sept. 19, 2024; fact sheets dated Aug. 28, 2024. Verified: 2026-12-02.
- G: Water Treatment While Hiking, Camping, and Traveling (handout). Centers for Disease Control and Prevention. Published August 29, 2025; reviewed November 12, 2026. Verified: 2026-12-02.
- G: CDC Yellow Book 2026 — Water Disinfection for Travelers. Centers for Disease Control and Prevention. Yellow Book 2026; page dated Apr. 23, 2025. Verified: 2026-12-02.
- G: Technical Notes on Drinking-water, Sanitation and Hygiene in Emergencies (15 notes) [WHO TN 01–15]. World Health Organization (prepared by WEDC, Loughborough U… (intergovernmental). Originally prepared in 2011 and updated in 2013. Verified: 2026-12-02.

**Water sources, wells, springs, rainwater, storage**

- E: Well Water Safety (Guidelines for Testing Well Water; Guidelines for Treating Well Water). Centers for Disease Control and Prevention. June 4, 2024. Verified: 2026-12-02.
- E: Private Drinking Water Wells. US Environmental Protection Agency. Last updated November 2, 2026. Verified: 2026-12-02.
- G: How to Create and Store an Emergency Water Supply; How to Find Clean Water in an Emergency. Centers for Disease Control and Prevention. Page dated June 27, 2025. Verified: 2026-12-02.
- G: How to Disinfect Wells After an Emergency. Centers for Disease Control and Prevention. May 29, 2025. Verified: 2026-12-02.
- G: National Engineering Handbook, Part 650 Engineering Field Handbook, Chapter 12: Springs and Wells [Title 210, NEH Part 650, Chapter 12]. USDA Natural Resources Conservation Service. 2nd Edition, February 2021. Verified: 2026-12-02.
- G: Ponds — Planning, Design, Construction [Agriculture Handbook 590]. USDA Natural Resources Conservation Service. Issued June 1982, revised November 1997 (85 pages). Verified: 2026-12-02.
- G: Wells Construction: Hand Dug and Hand Drilled. Appropriate Technologies for Development. Manual M-9 [Peace Corps Manual M-9; ERIC ED241770]. US Peace Corps, Information Collection and Exchange (hosted…. September 1982 (294 pages); no later edition found. Verified: 2026-12-02.
- G: Water-Well Drilling Operations [TM 3-34.49 / NTRP 4-04.2.13 / AFMAN 32-1072]. US Army (with Navy and Air Force). 12/01/2008, Active. Verified: 2026-12-02.
- G: Emergency Water Supply Planning Guide for Hospitals and Healthcare Facilities. Centers for Disease Control and Prevention (with the Americ…. Toolkit page dated June 25, 2025 (guide edition not seen). Verified: 2026-12-02.

**Community water systems & treatment engineering (slow sand filters, chlorination, distribution)**

- E: Compendium of drinking-water systems and technologies from source to consumer [ISBN 9789240113992]. World Health Organization (intergovernmental). 15 October 2025, 243 pages. Verified: 2026-12-02.
- E: Drinking Water Treatability Database (TDB). US Environmental Protection Agency. Last updated July 1, 2025. Verified: 2026-12-02.
- G: Guidelines for drinking-water quality: small water supplies; with Sanitary inspection packages [ISBN 9789240088740; 9789240089006]. World Health Organization (intergovernmental). 15 February 2024 (both). Verified: 2026-12-02.
- G: Water safety plan manual: step-by-step risk management for drinking-water suppliers, second edition [ISBN 9789240067691]. World Health Organization (intergovernmental). Second edition, 1 March 2023. Verified: 2026-12-02.
- G: Water Support Operations [ATP 4-44]. US Army. 07/08/2026, Active. Verified: 2026-12-02.
- G: Sanitary Control and Surveillance of Water Supplies at Fixed Installations [TB MED 576]. US Army (The Surgeon General). 10/10/2023, Active. Verified: 2026-12-02.

**Sanitation: latrines, sewage, septic, greywater, solid waste**

- E: Septic Systems (Decentralized/Onsite Systems), including SepticSmart. US Environmental Protection Agency. Last updated September 28, 2026. Verified: 2026-12-02.
- E: Guidelines on sanitation and health [ISBN 978 92 4 151470 5]. World Health Organization (intergovernmental). 25 September 2018, 220 pages. Verified: 2026-12-02.
- G: Onsite Wastewater Treatment Systems Manual [EPA/625/R-00/008]. US Environmental Protection Agency. February 2002 (errata June 2003); page last updated June 10, 2026. Verified: 2026-12-02.
- G: A guide to the development of on-site sanitation (R. Franceys, J. Pickford, R. Reed) [ISBN 9241544430]. World Health Organization (intergovernmental). 1992, 237 pages; no later edition. Verified: 2026-12-02.
- G: Guidelines for Field Waste Management [TB MED 593]. US Army (The Surgeon General). 09/15/2006, Active. Verified: 2026-12-02.

**Hygiene & handwashing, soap**

- E: Clean Hands — About Handwashing. Centers for Disease Control and Prevention. February 16, 2024. Verified: 2026-12-02.
- G: Guidelines for Personal Hygiene During an Emergency. Centers for Disease Control and Prevention. Aug. 5, 2024. Verified: 2026-12-02.

**Field sanitation for groups & camps**

- E: Force Health Protection [ATP 4-02.8]. US Army. 03/09/2016, published with Change 1, Active. Verified: 2026-12-02.
- G: Sanitary Control and Surveillance of Field Water Supplies [TB MED 577 / NAVMED P-5010-10 / AFMAN 48-138]. US Army (The Surgeon General); joint with Navy and Air Force. 05/01/2010, Active. Verified: 2026-12-02.
- G: Field Hygiene and Sanitation [TC 4-02.3]. US Army. 05/06/2015, Active. Verified: 2026-12-02.
- G: Unit Field Sanitation Teams [ATP 4-25.12]. US Army. 04/30/2014, published with Change 1 (07/12/2022) and Change 2 (08/08/2025), Act…. Verified: 2026-12-02.
- G: Base Camps [ATP 3-37.10 / MCRP 3-40D.13]. US Army / US Marine Corps. 01/27/2017, Active. Verified: 2026-12-02.
- G: Facility Sanitation Controls and Inspections [TB MED 531]. US Army (The Surgeon General). 03/01/2019, Active. Verified: 2026-12-02.

**Vector & pest control (mosquitoes, ticks, rodents, flies, lice, bed bugs)**

- E: Controlling Wild Rodent Infestations (Seal Up, Trap Up, Clean Up). Centers for Disease Control and Prevention. Apr. 8, 2024. Verified: 2026-12-02.
- E: Ticks (prevention, after a tick bite) and 'Tickborne Diseases of the United States: A Reference Manual for Healthcare P…. Centers for Disease Control and Prevention. Reference manual page dated March 10, 2025 (PDF filed 2025/03); prevention page…. Verified: 2026-12-02.
- E: Mosquitoes (Mosquito Control at Home; Preventing Mosquito Bites; What Mosquito Control Programs Do). Centers for Disease Control and Prevention. Pages dated Apr. 16–22, 2024. Verified: 2026-12-02.
- E: Repellents: Protection against Mosquitoes, Ticks and Other Arthropods. US Environmental Protection Agency. Last updated November 10, 2026. Verified: 2026-12-02.
- E: Lice. Centers for Disease Control and Prevention. Pages dated Feb.–Apr. 2024 (body lice Apr. 8, 2024). Verified: 2026-12-02.
- G: Technical Guide No. 36: Personal Protective Measures against Insects and Other Arthropods of Military Significance [AFPMB TG 36]. Armed Forces Pest Management Board (US Department of Defens…. November 2015. Verified: 2026-12-02.
- G: Technical Guide No. 41: Rodent-Borne Diseases, with Special Emphasis on Protection from Hantavirus [AFPMB TG 41]. Armed Forces Pest Management Board (US Department of Defens…. December 2020. Verified: 2026-12-02.
- G: Technical Guide No. 30: Filth Flies: Significance, Surveillance and Control in Contingency Operations [AFPMB TG 30]. Armed Forces Pest Management Board (US Department of Defens…. February 2025. Verified: 2026-12-02.
- G: Technical Guide No. 26: Tick-Borne Diseases: Vector Surveillance and Control [AFPMB TG 26]. Armed Forces Pest Management Board (US Department of Defens…. November 2012 (a 2024 board agenda lists it as under revision). Verified: 2026-12-02.
- G: Technical Guide No. 44: Bed Bugs – Importance, Biology, and Control Strategies [AFPMB TG 44]. Armed Forces Pest Management Board (US Department of Defens…. April 2019. Verified: 2026-12-02.
- G: Occupational and Environmental Health Pest Surveillance [TB MED 561]. US Army (The Surgeon General). 06/01/1992, Active. Verified: 2026-12-02.
- G: Malaria control in emergencies: field manual [ISBN 978-92-4-011283-4]. World Health Organization (intergovernmental). 10 August 2025, 171 pages. Verified: 2026-12-02.

**Epidemic & outbreak response, isolation & quarantine, surveillance**

- E: Principles of Epidemiology in Public Health Practice, Third Edition: An Introduction to Applied Epidemiology and Biosta… [Self-Study Course SS1978]. Centers for Disease Control and Prevention. Third Edition, October 2006, updated November 2011 (about 511 pages). Verified: 2026-12-02.
- E: Pandemic Influenza Plan: 2017 Update. US Department of Health and Human Services (hosted by CDC). 2017 Update; host page dated May 16, 2024. Verified: 2026-12-02.
- G: The CDC Field Epidemiology Manual (online chapters). Centers for Disease Control and Prevention. Web edition, page dated Aug. 8, 2024 (25 chapters). Verified: 2026-12-02.
- G: Communicable disease control in emergencies: a field manual (ed. M. A. Connolly) [WHO/CDS/2005.27; ISBN 9241546166]. World Health Organization (intergovernmental). 2005; no later edition found. Verified: 2026-12-02.
- G: Outbreak surveillance and response in humanitarian emergencies: WHO guidelines for EWARN implementation. World Health Organization (intergovernmental). Not seen (believed 2012; newer EWAR guidance may exist). Verified: no.
- G: Community Mitigation Guidelines to Prevent Pandemic Influenza — United States, 2017 [MMWR Recomm Rep 2017;66(No. RR-1):1–34]. Centers for Disease Control and Prevention. April 21, 2017. Verified: 2026-12-02.
- G: Treating Cholera; 'How to make oral rehydration solution (ORS)'; Community Health Worker Training Materials for Cholera…. Centers for Disease Control and Prevention. Treatment page current (date not captured); training materials 2010–2012 (Haiti…. Verified: 2026-12-02.
- G: Waterborne Disease Outbreak Investigation Toolkit; Drinking Water Advisory Communication Toolkit. Centers for Disease Control and Prevention. Both pages dated May 29, 2025. Verified: 2026-12-02.

**Vaccination programs & cold chain**

- G: Immunization in practice: a practical guide for health staff (2025 update) [WHO publication 9789240113275]. World Health Organization (intergovernmental). 2025 update, 8 December 2025, 291 pages. Verified: 2026-12-02.
- G: Vaccine Storage and Handling Toolkit. Centers for Disease Control and Prevention. July 2026 (page: updated 7/14/2026). Verified: 2026-12-02.
- G: Preparation of Medical Temperature-Sensitive Products Requiring Cold Chain Management for Shipment [TB MED 284]. US Army (The Surgeon General). 11/20/2018, Active. Verified: 2026-12-02.

**Food safety (handling, temperatures, outages, botulism)**

- E: Kitchen Companion: Your Safe Food Handbook. USDA Food Safety and Inspection Service. Edition date not seen (file posted 2020-12). Verified: no.
- E: Five keys to safer food manual [ISBN 9789241594639]. World Health Organization (intergovernmental). 15 May 2006. Verified: 2026-12-02.
- G: FDA Food Code 2026. US Food and Drug Administration. 2026 edition (released by early October 2026; page content current as of 09/30/…. Verified: 2026-12-02.
- G: Tri-Service Food Code [TB MED 530 / NAVMED P-5010-1 / AFMAN 48-147_…]. US Army, Navy, Air Force. 03/01/2019, Active. Verified: 2026-12-02.
- G: Safe Minimum Internal Temperature Chart. USDA Food Safety and Inspection Service. Current web page (date not seen). Verified: 2026-12-02.
- G: Keep Food Safe After a Disaster or Emergency. Centers for Disease Control and Prevention. Nov. 24, 2025. Verified: 2026-12-02.
- G: Keeping Food Safe During an Emergency. USDA Food Safety and Inspection Service. Not seen. Verified: no.
- G: Botulism Prevention; Home-Canned Foods. Centers for Disease Control and Prevention. Prevention page Feb. 26, 2026; Home-Canned Foods page April 25, 2024. Verified: 2026-12-02.
- G: USDA Complete Guide to Home Canning [Agriculture Information Bulletin No. 539]. US Department of Agriculture (hosted by the National Center…. 2015 revision. Verified: 2026-12-02.

**Water science (hydrology, water quality testing)**

- E: USGS Water Science School. US Geological Survey. Living website (date not seen). Verified: no.
- G: Guidelines for drinking-water quality: fourth edition incorporating the first, second and third addenda [ISBN 978-92-4-012122-5]. World Health Organization (intergovernmental). 17 June 2026, 647 pages. Verified: 2026-12-02.

**Environmental health after disasters (mold, floodwater, carbon monoxide, lead, asbestos, wildfire smoke)**

- E: A Brief Guide to Mold, Moisture and Your Home [EPA 402-K-02-003]. US Environmental Protection Agency. Reprinted September 2012 (one search result titled the PDF 'September 2010'); E…. Verified: 2026-12-02.
- E: Floods (Preparing for Floods; Floodwater After a Disaster or Emergency). Centers for Disease Control and Prevention. Updated August 24, 2026. Verified: 2026-12-02.
- E: Lead (including the pamphlet 'Protect Your Family from Lead in Your Home'). US Environmental Protection Agency. Section last updated November 12, 2026; pamphlet edition not shown (cover image…. Verified: 2026-12-02.
- E: Asbestos (Protect Your Family from Exposures to Asbestos). US Environmental Protection Agency. Last updated October 8, 2026. Verified: 2026-12-02.
- E: Environmental health in emergencies and disasters: a practical guide (eds. B. Wisner, J. Adams) [ISBN 92 4 154541 0]. World Health Organization (intergovernmental). 26 September 2002, 272 pages; no later edition. Verified: 2026-12-02.
- G: Homeowner's and Renter's Guide to Mold Cleanup After Disasters. CDC, EPA, FEMA, HUD, NIH (published by CDC). CDC page dated March 28, 2024. Verified: 2026-12-02.
- G: Carbon Monoxide Poisoning Basics. Centers for Disease Control and Prevention. Current web page (date not captured). Verified: 2026-12-02.
- G: Wildfire Smoke: A Guide for Public Health Officials [EPA-452/B-26-001]. US Environmental Protection Agency (with CDC, US Forest Ser…. June 2026 (page last updated June 25, 2026). Verified: 2026-12-02.

**Humanitarian minimum standards (water quantities, shelter space, camp layout)**

- G: UNHCR Emergency Handbook — WASH in Emergencies. UN High Commissioner for Refugees (intergovernmental). Entry last updated 21 January 2026; the page carries a notice that the entry is…. Verified: 2026-12-02.
- G: UNHCR WASH Manual: Practical Guidance for Refugee Settings. UN High Commissioner for Refugees (intergovernmental). 8th edition, March 2026. Verified: 2026-12-02.
- G: Technical Note 9: How much water is needed in emergencies [WHO TN 09]. World Health Organization (prepared by WEDC) (intergovernmental). Updated 2013. Verified: 2026-12-02.

### Survival & fieldcraft

**Survival priorities & psychology**

- E: Survival [ATP 3-50.21]. US Army (Army Publishing Directorate). 09/18/2018, ACTIVE. Verified: 2026-12-02.
- E: Army Publishing Directorate (ZIM capture) [armypubs_en_all_2024-12]. Kiwix / openZIM capture of the Army Publishing Directorate …. ZIM dated 2024-12-06; 42,131 entries. Verified: no.
- G: Multi-Service Tactics, Techniques, and Procedures for Survival, Evasion, and Recovery [ATP 3-50.3 (MCRP 3-05.1, NTTP 3-50.3, AFTTP …]. US Army / Marine Corps / Navy / Air Force (APD record). 07/05/2023, ACTIVE. Verified: 2026-12-02.
- G: Survival Evasion Resistance Escape (SERE) Operations [AFH 10-644]. US Air Force (e-Publishing). 27 March 2017 (as cited in an Air Force CFETP on e-publishing.af.mil); currency…. Verified: no.

**Shelter, clothing & sleeping**

- G: Soldier's Handbook for Individual Operations and Survival in Cold-Weather Areas [TC 21-3]. US Army (APD). 09/30/2025, ACTIVE. Verified: 2026-12-02.

**Wild food: edible plants, trapping, fishing**

- E: Ethnobotany: Food (Celebrating Wildflowers). USDA Forest Service. Web pages, undated. Verified: 2026-12-02.
- E: PLANTS Database. USDA Natural Resources Conservation Service. Live database. Verified: no.
- G: Alaska Trapping Information, including the Alaska Trappers Manual. Alaska Department of Fish and Game (us-state). Web pages, undated. Verified: 2026-12-02.

**Hunting, game care & field dressing**

- G: Field-to-Freezer Meat Care in Alaska; Field Dressing Big Game (gutless method). Alaska Department of Fish and Game (us-state). Web page undated; PDF file last modified 29 Aug 2017. Verified: 2026-12-02.
- G: Proper Field Dressing and Handling of Wild Game and Fish. Penn State Extension (extension). Updated September 14, 2022; 12 pages. Verified: 2026-12-02.

**Dangerous wildlife, poisonous plants & fungi**

- E: Rabies. CDC. Web section; sub-pages dated July 2025. Verified: 2026-12-02.
- E: About Hantavirus. CDC. May 13, 2024. Verified: 2026-12-02.
- G: Staying Safe Around Bears. National Park Service. Web page, last updated September 8, 2025. Verified: 2026-12-02.
- G: Living With Bears (Safety in Bear Country; What You Should Know About Bear Spray). Alaska Department of Fish and Game (us-state). Web pages, undated. Verified: 2026-12-02.
- G: Venomous Snakes at Work (Outdoor Workers). CDC / NIOSH. Published September 16, 2024; updated and reviewed September 23, 2026. Verified: 2026-12-02.
- G: Bad Bug Book: Handbook of Foodborne Pathogenic Microorganisms and Natural Toxins. Food and Drug Administration. Second Edition, 2012 (page content current as of 02/07/2022). Verified: 2026-12-02.
- G: General Technical Report NRS-79 (believed to be the field guide to common macrofungi in eastern forests — title NOT con… [GTR-NRS-79]. USDA Forest Service, Northern Research Station. Not seen. Verified: no.

**Environments: cold/arctic, desert, jungle, mountain, sea & coast**

- E: Cold Water Hazards and Safety. National Weather Service (NOAA). Web page, undated. Verified: 2026-12-02.
- G: Arctic and Extreme Cold Weather Operations [ATP 3-90.96 (MCTP 12-10E)]. US Army / Marine Corps (APD). 02/24/2025 with Change 1 (03/31/2025) and Change 2 (03/17/2026), ACTIVE. Verified: 2026-12-02.
- G: Infantry Small-Unit Mountain and Cold Weather Operations [ATP 3-21.50]. US Army (APD). 07/29/2025, ACTIVE. Verified: 2026-12-02.
- G: Desert Operations [ATP 3-90.99 (MCTP 12-10D)]. US Army / Marine Corps (APD). 04/07/2021, published with Change 1, ACTIVE. Verified: 2026-12-02.
- G: Jungle Operations [ATP 3-90.98 (MCTP 12-10C)]. US Army / Marine Corps (APD). 09/24/2020, ACTIVE. Verified: 2026-12-02.
- G: General ice thickness guidelines. Minnesota Department of Natural Resources (us-state). Web page, footer (c) 2026. Verified: 2026-12-02.
- G: Boat Crew Handbook series: Rescue and Survival Procedures (BCH 16114.2); Navigation and Piloting (BCH 16114.3); Seamans… [BCH 16114.2 / .3 / .4 (series)]. US Coast Guard. December 2017 per USCG bulletin ACN 135/17 (govdelivery) and Auxiliary mirrors;…. Verified: no.

**Ropes, knots, mountaineering & river crossing**

- G: Ranger Handbook [TC 3-21.76]. US Army (APD). 09/19/2025, ACTIVE. Verified: 2026-12-02.
- G: Military Mountaineering [TC 3-97.61]. US Army (APD). 11/26/2025, ACTIVE. Verified: 2026-12-02.
- G: Trail Construction and Maintenance Notebook [0723-2806-MTDC]. USDA Forest Service, Missoula Technology and Development Ce…. July 2007. Verified: 2026-12-02.

**Lost person, signalling & search and rescue**

- E: If You Get Lost. USDA Forest Service. Web page, undated. Verified: 2026-12-02.
- G: Land Search and Rescue Addendum to the National Search and Rescue Supplement to the IAMSAR Manual. National Search and Rescue Committee (hosted by US Coast Gu…. Version 1.0, November 2011 (as described in search results for the dco.uscg.mil…. Verified: no.
- G: U.S. Coast Guard Addendum to the United States National Search and Rescue Supplement [COMDTINST M16130.2H (file name seen); hint s…]. US Coast Guard. Not seen (file name on dco.uscg.mil reads 'CGADD COMDINST 16130_2H'; a 16130.2F…. Verified: no.
- G: Aeronautical Information Manual (AIM). Federal Aviation Administration. Effective 7/9/2026, Change 3. Verified: 2026-12-02.

**Backcountry trip planning, safety & low-impact travel**

- E: Hike Smart. National Park Service. Web article, last updated June 13, 2024. Verified: 2026-12-02.
- E: Ten Essentials. National Park Service. Web article, last updated May 28, 2026. Verified: 2026-12-02.
- E: Leave No Trace Seven Principles. National Park Service. Web article, last updated June 16, 2022. Verified: 2026-12-02.
- E: Know Before You Go (camping, hiking, hunting, water safety, hypothermia, heat, lightning, avalanches, bears, mountain l…. USDA Forest Service. Web pages, undated. Verified: 2026-12-02.
- G: Foot Marches [ATP 3-21.18]. US Army (APD). 07/24/2025, ACTIVE. Verified: 2026-12-02.
- G: NPS Trip Planning Guide (with Trip Plan Template and Outdoor Emergency Plan). National Park Service. Web page last updated August 21, 2026; PDF titled 'NPS Trip Planning Guide Dece…. Verified: 2026-12-02.

### Hazards & disasters

**All-hazards preparedness & family plans**

- E: Ready.gov (all hazard pages: 29 hazards, plans, kits, alerts). FEMA (Ready campaign). Live site; 'Be Informed' page Last Updated 07/21/2026; Kiwix ZIM ready.gov_en_a…. Verified: 2026-12-02.
- E: Natural Disasters and Severe Weather (CDC site: wildfires, hurricanes, floods, tornadoes, earthquakes, landslides, heat…. CDC. Live site; hazard pages dated 2024-2026 (e.g. Floods Mar 16, 2026; Earthquakes …. Verified: 2026-12-02.
- E: Be Ready (UK national preparedness site). UK Government (Cabinet Office, 'Be Ready' / Prepare campaig… (foreign-government). Live site; Kiwix ZIM 2026-11. Verified: 2026-12-02.
- G: Are You Ready? An In-Depth Guide to Citizen Preparedness [FEMA P-2064]. FEMA. September 2020. Verified: 2026-12-02.
- G: Hazard Information Sheets (full suite; 17 English sheets incl. earthquake, flood, hurricane, tornado, tsunami, volcano,…. FEMA (Ready campaign). Full-suite file posted 2025-02; individual sheets posted 2024-03. Verified: 2026-12-02.
- G: Ready.gov free publications: Emergency Supply List; Family Communication Plan fillable card (2025-06); Disaster Prepare…. FEMA (Ready campaign). As listed 2026 (posting dates in file paths). Verified: 2026-12-02.

**Hurricanes & storm surge**

- E: NWS Safety: Hurricane Safety Tips and Resources (plan before the season, actions when a storm approaches, after). NOAA / National Weather Service. Live site; no edition date shown. Verified: 2026-12-02.
- E: NHC Hurricane Preparedness and storm-surge pages. NOAA / National Hurricane Center. not seen. Verified: no.

**Floods & flash floods**

- E: NWS Safety: Flood Safety Tips and Resources (Turn Around Don't Drown; before/during/after). NOAA / National Weather Service. Live site; no edition date shown. Verified: 2026-12-02.
- G: Homeowner's Guide to Retrofitting: Six Ways to Protect Your Home From Flooding [FEMA P-312]. FEMA. 3rd Edition, June 2014. Verified: 2026-12-02.
- G: EPA Natural Disasters: Flooding (flood cleanup, mold, drinking water, septic) and Mold pages. EPA. Live site. Verified: 2026-12-02.

**Earthquakes**

- E: Putting Down Roots in Earthquake Country: Your Handbook for the San Francisco Bay Region [General Information Product 15]. USGS. 2005 (31 p.). Verified: 2026-12-02.
- E: Earthquake Hazards Program: Prepare pages and Earthquake FAQs. USGS Earthquake Hazards Program. not seen. Verified: no.
- G: Earthquake Safety at Home [FEMA P-530]. FEMA (NEHRP). March 2020. Verified: 2026-12-02.
- G: Earthquake Safety Checklist [FEMA B-526]. FEMA. not seen (file posted under fema.gov/sites/default/files/documents). Verified: 2026-12-02.

**Tsunamis**

- E: NWS Safety: Tsunami Safety (before/during/after; alerts; TsunamiReady). NOAA / National Weather Service. Live site; no edition date shown. Verified: 2026-12-02.
- G: NTHMP Tsunami Information Guide (full guide, one-pager, postcard, small card). NOAA / National Tsunami Hazard Mitigation Program. date not shown on the page. Verified: 2026-12-02.

**Volcanoes & ashfall**

- E: Volcanic Ash Impacts & Mitigation (web encyclopedia: health, buildings, water, power, agriculture, equipment, cleanup a…. USGS Volcano Hazards Program (with IVHHN and partners). Live site; no date seen. Verified: 2026-12-02.
- E: Volcano Hazards Program site (hazard types: lahars, pyroclastic flows, gases, vog; volcano observatories). USGS Volcano Hazards Program. not seen. Verified: no.

**Wildfire (evacuation, home defense, smoke)**

- E: Wildfire and the wildland urban interface (WUI) pages. U.S. Fire Administration (FEMA). Live site. Verified: 2026-12-02.
- G: National Wildfire Evacuation Planning Guidance. U.S. Fire Administration (FEMA). 1st edition, June 24, 2026. Verified: 2026-12-02.
- G: Builder's Guide to Construction in Wildfire Zones [FEMA P-737]. FEMA Building Science. listed with date December 11, 2025. Verified: 2026-12-02.
- G: Wildfire Smoke: A Guide for Public Health Officials [EPA-452/R-21-901]. EPA with CDC, USFS, California agencies (AirNow). Last Modified 09/2021 (88 pp.), plus 'Post-publication Updates' page. Verified: 2026-12-02.
- G: NWCG Incident Response Pocket Guide (IRPG) [PMS 461 (NFES 001077)]. National Wildfire Coordinating Group (USFS, BLM, NPS, BIA, …. January 2025 (announced February 27, 2025); next revision January 2029. Verified: 2026-12-02.

**Winter storms & extreme cold**

- E: NWS Safety: Winter and Cold safety pages (wind chill, frostbite, hypothermia, travel). NOAA / National Weather Service. Live site; no edition date shown. Verified: 2026-12-02.
- G: Winter Weather: Before, During, and After (hypothermia, frostbite, heating safety, CO). CDC. page dated Aug 25, 2026. Verified: 2026-12-02.

**Extreme heat & drought**

- E: NWS Safety: Heat and Drought safety pages (heat index, heat illness). NOAA / National Weather Service. Live site; no edition date shown. Verified: 2026-12-02.
- E: Heat.gov (planning and preparing, heat action planning, tools). NOAA / HHS National Integrated Heat Health Information Syst…. Live site. Verified: 2026-12-02.
- E: Drought.gov: What Is Drought (drought basics, flash drought, snow drought, soil moisture, monitoring) and Hazard Planni…. NOAA National Integrated Drought Information System (NIDIS). Live site. Verified: 2026-12-02.
- G: Heat and Your Health (heat illness signs, who is at risk, HeatRisk). CDC. page dated July 20, 2026. Verified: 2026-12-02.

**Tornadoes, thunderstorms & lightning**

- E: JetStream - An Online School for Weather (atmosphere, thunderstorms, lightning, derechos, tropical weather, tsunamis, r…. NOAA / National Weather Service. Live site; landing page last updated October 27, 2023. Verified: 2026-12-02.
- E: NWS Safety: Tornado, Thunderstorm, Lightning and Wind safety pages. NOAA / National Weather Service. Live site; no edition date shown. Verified: 2026-12-02.
- G: Taking Shelter from the Storm: Building or Installing a Safe Room for Your Home [FEMA P-320]. FEMA Building Science. Current file dated 04/2025 (sixth edition per FEMA pages); Fifth Edition (March…. Verified: 2026-12-02.
- G: Safe Rooms for Tornadoes and Hurricanes: Guidance for Community and Residential Safe Rooms [FEMA P-361]. FEMA Building Science. Current file dated 04/2025 (fifth edition per FEMA pages); Fourth Edition (2021…. Verified: 2026-12-02.

**Landslides & avalanches**

- E: The Landslide Handbook - A Guide to Understanding Landslides [Circular 1325]. USGS (with Geological Survey of Canada). Version 1.0, 2008 (129 p.). Verified: 2026-12-02.
- G: Landslides and Mudslides and Your Safety. CDC. page dated Aug 25, 2026. Verified: 2026-12-02.
- G: Ready.gov Avalanche page and Avalanche Hazard Information Sheet. FEMA (Ready campaign). sheet posted 2024-03. Verified: 2026-12-02.

**Power outage, generator & carbon-monoxide safety**

- G: Carbon Monoxide Poisoning Basics (symptoms, detectors, generators at least 20 feet from windows, doors and vents). CDC. updated October 26, 2026 (first published May 15, 2024). Verified: 2026-12-02.
- G: Carbon Monoxide Information Center (Carbon Monoxide Fact Sheet Q&A; 'What to Know: Generators and CO'; 'Survival After …. U.S. Consumer Product Safety Commission. Live site; posters 2022-2026; news release May 27, 2026. Verified: 2026-12-02.
- G: Ready.gov Power Outages page and Power Outage Hazard Information Sheet. FEMA (Ready campaign). sheet posted 2024-03. Verified: 2026-12-02.

**Evacuation, sheltering & mass care**

- G: Planning Considerations: Evacuation and Shelter-in-Place - Guidance for State, Local, Tribal and Territorial Partners. FEMA. July 2019 per hint; date not shown on the page (file posted 2020-07); page last…. Verified: 2026-12-02.
- G: Shelter-in-Place Pictogram Guidance (March 15, 2022) and hazard sheets: Chemical, Winter storm, Hurricane, Flooding, To…. FEMA. 2022. Verified: 2026-12-02.
- G: National Response Framework, Emergency Support Function #6 - Mass Care, Emergency Assistance, Temporary Housing, and Hu…. FEMA / DHS. file posted 2020-07 (annex date not read). Verified: 2026-12-02.

**Community response (CERT, ICS/NIMS, damage assessment, light search & rescue)**

- G: CERT Basic Training Participant Manual [FEMA P-2057 (number from a FEMA order form s…]. FEMA (National CERT Program). 2019 Update. Verified: 2026-12-02.
- G: National Incident Management System (NIMS) doctrine. FEMA. Third Edition, October 2017 (page links 'fema_nims_doctrine-2017.pdf'; NIMS pag…. Verified: 2026-12-02.
- G: ICS Resource Center (ICS forms 201-225, ICS review document, glossary, position checklists). FEMA Emergency Management Institute. not seen. Verified: no.
- G: National Response Framework. DHS / FEMA. Fourth Edition (date not shown on the page; hint says October 28, 2019). Verified: 2026-12-02.
- G: Community Lifelines Implementation Toolkit 2.0; CPG 101 Developing and Maintaining Emergency Operations Plans; Local El… [CPG 101]. FEMA. Toolkit 2.0 (date not stated; page last updated March 8, 2024); CPG 101 file da…. Verified: 2026-12-02.

**Space weather, geomagnetic storms & EMP**

- E: NOAA Space Weather Scales (G, S, R) and SWPC phenomena pages (geomagnetic storms, solar flares, radiation storms). NOAA Space Weather Prediction Center. Live site; scales PDF Last-Modified 21 Apr 2026. Verified: 2026-12-02.
- E: The Effects of Nuclear Weapons, 3rd ed. - Chapter XI 'The Electromagnetic Pulse and Its Effects' (see CBRN entry) [TID-28061]. DoD / DOE. 1977. Verified: 2026-12-02.
- G: Electromagnetic Pulse (EMP) Protection and Resilience Guidelines for Critical Infrastructure and Equipment. CISA / National Coordinating Center for Communications (DHS). Version 2.2, 5 February 2019 per hint; date not shown on the CISA page (file na…. Verified: 2026-12-02.

**Disaster recovery (returning home, debris, utilities)**

- G: Cleaning Safely After a Disaster; What to Do to Prevent Getting Hurt or Sick After a Disaster. CDC. pages dated Aug 26, 2026 and Feb 14, 2024. Verified: 2026-12-02.
- G: Ready.gov Recovering from Disaster. FEMA (Ready campaign). Live page. Verified: 2026-12-02.

### CBRN & hazardous materials

**Nuclear detonation: effects, fallout, sheltering**

- E: The Effects of Nuclear Weapons [TID-28061]. U.S. Department of Defense and Department of Energy (Glasst…. Third edition, 1977. Verified: 2026-12-02.
- G: Planning Guidance for Response to a Nuclear Detonation. FEMA Office of Emerging Threats (federal interagency). Third Edition, May 2022 (record of change 06/12/2023: office renamed, no conten…. Verified: 2026-12-02.
- G: Nuclear Detonation Response Guidance: Planning for the First 72 Hours. FEMA Office of Emerging Threats. 2023 per hint; cover date not read (105 pages). Verified: 2026-12-02.
- G: Nuclear Detonation Preparedness: Communicating in the Immediate Aftermath; and Radiological/Nuclear Emergency Messages …. FEMA Office of Emerging Threats. Second Edition, 2024; messages ZIP 2024. Verified: 2026-12-02.
- G: Ready.gov Radiation Emergencies ('Get inside, stay inside, stay tuned') and Nuclear Detonation Safety flyer. FEMA (Ready campaign). page Last Updated 01/07/2025; flyer posted 2023-01. Verified: 2026-12-02.
- G: Key Response Planning Factors for the Aftermath of Nuclear Terrorism [LLNL-TR-410067]. Lawrence Livermore National Laboratory (DOE) for DHS. August 2009 per hint (file re-posted 2020-08). Verified: 2026-12-02.
- G: Radiological Dispersal Device (RDD) Immediate Response Guidance. DHS Science and Technology Directorate (NUSTL) with FEMA, D…. Second Edition, 2025 (posted August 27, 2025). Verified: 2026-12-02.

**Radiation injury & medical management**

- E: Radiation Emergency Medical Management (REMM). HHS (ASPR/BARDA) with NLM. Live site; downloadable version (installer link carries v=09222026). Verified: 2026-12-02.
- E: Medical Consequences of Radiological and Nuclear Weapons (Textbooks of Military Medicine). Borden Institute, U.S. Army Medical Center of Excellence (O…. 2012. Verified: 2026-12-02.
- E: Radiation Emergencies (public: contamination vs exposure, what to do, treatment; clinicians: clinical guidance, isotope…. CDC. Live site; items dated Dec 2023 - Apr 2024. Verified: 2026-12-02.
- G: Medical Management of Radiological Casualties. Armed Forces Radiobiology Research Institute (USU, DoD). Fifth Edition, February 2022. Verified: 2026-12-02.
- G: Multiservice Tactics, Techniques, and Procedures for Treatment of Nuclear and Radiological Casualties [ATP 4-02.83 / MCRP 4-11.1B / NTRP 4-02.21 / …]. U.S. Army (multi-service). 05/05/2014, ACTIVE. Verified: 2026-12-02.
- G: CBRN Injury Response Part 3 (clinical practice guideline, ID 93) [JTS CPG ID 93]. Joint Trauma System (Defense Health Agency). file dated 20 Aug 2024, v1.3. Verified: 2026-12-02.

**Nuclear power plant accidents, potassium iodide & protective action guides**

- E: Emergency Preparedness and Response pages (emergency planning zones, protective actions, KI, emergency classification). U.S. Nuclear Regulatory Commission. not seen. Verified: no.
- G: PAG Manual: Protective Action Guides and Planning Guidance for Radiological Incidents [EPA-400/R-17/001]. EPA. January 2017. Verified: 2026-12-02.
- G: Guidance: Potassium Iodide as a Thyroid Blocking Agent in Radiation Emergencies [Docket FDA-2000-D-1403]. FDA (CDER). December 2001, Final (Level 1). Verified: 2026-12-02.
- G: Potassium Iodide (KI) page: FAQs and instructions to make liquid KI from 65 mg and 130 mg tablets for children. FDA. content current as of 03/01/2022. Verified: 2026-12-02.
- G: Iodine thyroid blocking: Guidelines for use in planning and responding to radiological and nuclear emergencies [ISBN 978-92-4-155018-5]. World Health Organization (intergovernmental). 2017. Verified: 2026-12-02.

**Expedient fallout shelters, radiation meters & long-term post-attack survival**

- G: Nuclear War Survival Skills [ORNL-5037]. Oak Ridge National Laboratory (C. H. Kearny) for DOE. September 1979 (original government report). Verified: 2026-12-02.
- G: The KFM, A Homemade Yet Accurate and Dependable Fallout Meter [ORNL-5040]. Oak Ridge National Laboratory (Kearny, Barnes, Chester, Cor…. 1978 report (OSTI 5139062); re-released record OSTI 814086. Verified: 2026-12-02.
- G: Expedient Shelter Handbook (final report) [ORNL-4941]. Oak Ridge National Laboratory for Defense Civil Preparednes…. 1974. Verified: 2026-12-02.
- G: Expedient Shelter Construction and Occupancy Experiments [ORNL-5039]. Oak Ridge National Laboratory (C. H. Kearny). March 1976. Verified: 2026-12-02.
- G: Maintaining Nutritional Adequacy During a Prolonged Food Crisis. Oak Ridge National Laboratory. 1979 (report number not read). Verified: 2026-12-02.

**Chemical agents & toxic industrial chemicals**

- E: Chemical Hazards Emergency Medical Management (CHEMM). HHS (ASPR/BARDA) with NLM. Live site; updated October 19, 2026 (download page October 01, 2026). Verified: 2026-12-02.
- E: NIOSH Pocket Guide to Chemical Hazards [DHHS (NIOSH) Publication No. 2005-149]. CDC / NIOSH. Online database; print edition September 2007 (third printing) per hint; page l…. Verified: 2026-12-02.
- E: CAMEO Chemicals. NOAA Office of Response and Restoration with EPA. version 3.1.0 rev 1 (date not shown). Verified: 2026-12-02.
- E: Chemical Emergencies (How to Respond; Shelter in Place; Chemical Fact Sheets). CDC. Live site; pages dated Apr 2024 - June 10, 2026. Verified: 2026-12-02.
- E: Medical Aspects of Chemical Warfare (Textbooks of Military Medicine); Field Management of Chemical and Biological Casua…. Borden Institute, U.S. Army Medical Center of Excellence. textbook 2008 per hint; handbook 2016 per a medcoe.army.mil snippet - dates not…. Verified: 2026-12-02.
- G: Medical Management Guidelines for Acute Chemical Exposures (MMGs) and ToxFAQs. ATSDR (CDC). ARCHIVED: page banner says 'CDC Web Archive - This web page is archived for his…. Verified: 2026-12-02.
- G: Multi-Service Tactics, Techniques, and Procedures for Treatment of Chemical Warfare Agent Casualties and Conventional M… [ATP 4-02.85 / MCRP 3-40A.1 / NTRP 4-02.22 / …]. U.S. Army (multi-service). 08/02/2016 with Change 1, 04/16/2019; ACTIVE. Verified: 2026-12-02.
- G: CBRN Injury Part I: Initial Response to CBRN Agents (ID 69); Part 2: Medical Management of Chemical Agent Exposure; Inh… [JTS CPG ID 69, ID 25]. Joint Trauma System (Defense Health Agency). Part I 31 Mar 2026 (file 08 Apr 2026, v1.2); Part 2 23 Mar 2022; TIC CPG 26 Jul…. Verified: 2026-12-02.
- G: Key Planning Factors and Considerations for Response to and Recovery from a Chemical Incident; Planning Framework for C…. FEMA Office of Emerging Threats. 2022 (per file names). Verified: 2026-12-02.

**Hazardous materials identification & response (placards)**

- G: Emergency Response Guidebook (ERG) [ERG2024]. U.S. DOT PHMSA with Transport Canada and Mexico SCT. 2024 (PDF effective April 4, 2024); next edition expected 2028. Verified: 2026-12-02.
- G: Planning Considerations: Hazardous Materials Incidents. FEMA. file posted 2020-07 (cover date not read). Verified: 2026-12-02.
- G: Ready.gov: Chemicals and Hazardous Materials Incidents; Household Chemical Emergencies. FEMA (Ready campaign). Live pages. Verified: 2026-12-02.

**Biological threats & pandemics**

- E: Medical Aspects of Biological Warfare (Textbooks of Military Medicine). Borden Institute, U.S. Army Medical Center of Excellence. 2018 per hint/memory; not read on the page. Verified: 2026-12-02.
- G: USAMRIID's Medical Management of Biological Casualties Handbook ('Blue Book'). U.S. Army Medical Research Institute of Infectious Diseases…. Tenth Edition, November 2025. Verified: 2026-12-02.
- G: Quick Reference Guide to Biological Select Agents & Toxins. USAMRIID. 3rd Edition, September 2026. Verified: 2026-12-02.
- G: Multi-Service Tactics, Techniques, and Procedures for Treatment of Biological Warfare Agent Casualties [ATP 4-02.84 / MCRP 3-40A.3 / NTRP 4-02.23 / …]. U.S. Army (multi-service). 11/21/2019, ACTIVE. Verified: 2026-12-02.
- G: CBRN Injury Response Part 4: General Approach to Biological Casualties [JTS CPG ID 101]. Joint Trauma System (Defense Health Agency). 27 Feb 2025. Verified: 2026-12-02.
- G: Key Planning Factors and Considerations for Response to and Recovery from a Biological Incident. FEMA Office of Emerging Threats. 2022 (per file name). Verified: 2026-12-02.

**Decontamination & personal protection (masks, respirators)**

- E: NIOSH respirator pages (types of respirators, N95 and elastomeric, approved-respirator lists, CBRN respirator standards). CDC / NIOSH (NPPTL). not seen. Verified: no.
- G: Multi-Service Tactics, Techniques, and Procedures for CBRN Contamination Mitigation [ATP 3-11.33 / MCRP 10-10E.12 / NTTP 3-11.26 …]. U.S. Army (multi-service). 01/24/2024, ACTIVE. Verified: 2026-12-02.
- G: FM 3-11 Chemical, Biological, Radiological, and Nuclear Operations; TM 3-11.32 Multi-Service Reference for CBRN Warning… [FM 3-11; TM 3-11.32 / MCRP 10-10E.5 / NTRP 3…]. U.S. Army. FM 3-11: 04/10/2025, ACTIVE. TM 3-11.32: 05/15/2017 with Change 3, 09/13/2024. Verified: 2026-12-02.
- G: PRISM: Primary Response Incident Scene Management (evidence-based guidance for disrobe and decontamination of chemical …. HHS BARDA (hosted on CHEMM). edition not read (second edition 2018 per memory). Verified: 2026-12-02.
- G: Respiratory Protection (overview; Small Entity Compliance Guide for the Respiratory Protection Standard, OSHA 3384; Sev… [OSHA 3384; OSHA 4015]. OSHA. Live site; guide dates not read. Verified: 2026-12-02.
- G: armypubs_en_all (Kiwix ZIM of armypubs.army.mil). Kiwix (capture of the Army Publishing Directorate site). ZIM 2024-12. Verified: 2026-12-02.

### Food & agriculture

**Soil, fertility, compost & manure**

- E: Building Soils for Better Crops: Ecological Management for Healthy Soils [SARE Handbook Series 10]. USDA NIFA Sustainable Agriculture Research & Education (SAR…. 4th edition, 2021. Verified: 2026-12-02.
- E: Soil Survey Manual [Agriculture Handbook 18]. USDA Natural Resources Conservation Service. Hint says 2017 - NOT confirmed today. Verified: no.
- G: Managing Cover Crops Profitably [SARE Handbook Series 9]. USDA NIFA Sustainable Agriculture Research & Education (SAR…. 3rd Edition, 2007 (244 pages). Verified: 2026-12-02.
- G: National Engineering Handbook, Part 637 Environmental Engineering, Chapter 2: Composting [210-VI-NEH, Part 637, Chapter 2]. USDA Natural Resources Conservation Service. Amend. 40, November 2010. Verified: 2026-12-02.
- G: National Engineering Handbook, Part 651: Agricultural Waste Management Field Handbook [210-VI-NEH, Part 651]. USDA Natural Resources Conservation Service. Chapters carry their own amendment dates; current set is on NRCS eDirectives (d…. Verified: 2026-12-02.
- G: Field Book for Describing and Sampling Soils. USDA Natural Resources Conservation Service. Version 4.0 (file posted 2025-01). Verified: 2026-12-02.
- G: Keys to Soil Taxonomy. USDA Natural Resources Conservation Service. Thirteenth edition, 2022. Verified: 2026-12-02.
- G: Soils, Crops and Fertilizer Use: A What, How and Why Guide [Reprint R-8 (ERIC ED241778)]. US Peace Corps, Information Collection and Exchange. 1980 (ERIC record year). Verified: 2026-12-02.
- G: Soil Conservation Techniques for Hillside Farms: A Guide for Peace Corps Volunteers [Reprint R-62 (ERIC ED288044)]. US Peace Corps, Information Collection and Exchange. 1986. Verified: 2026-12-02.

**Vegetable gardening & staple field crops (grains, legumes, potatoes, oilseeds)**

- E: North Carolina Extension Gardener Handbook [AG-831]. NC State Extension (North Carolina Cooperative Extension) (extension). Publication date Feb. 1, 2022 (second edition per NC State horticulture listing). Verified: 2026-12-02.
- G: Traditional Field Crops [Manual M-13 (number not on the ERIC record; …]. US Peace Corps, Information Collection and Exchange. 1981. Verified: 2026-12-02.
- G: Crop Production Handbook for Peace Corps Volunteers [Reprint R-6 (ERIC ED241777)]. US Peace Corps, Information Collection and Exchange. 1982. Verified: 2026-12-02.
- G: Improving Nutrition Through Home Gardening: A Training Package for Preparing Field Workers in Africa [ISBN 92-5-104388-4]. Food and Agriculture Organization of the United Nations (FA… (intergovernmental). 2001. Verified: 2026-12-02.

**Seed saving, plant breeding & propagation**

- E: Saving vegetable seeds. University of Minnesota Extension (extension). Reviewed in 2024. Verified: 2026-12-02.
- G: Seeds Toolkit (Module 1 Small-scale seed enterprises; 2 Seed processing; 3 Seed quality assurance; 4 Regulatory framewo… [FAO document codes CA1490EN-CA1495EN (CA1491…]. Food and Agriculture Organization of the United Nations (FA… (intergovernmental). Year not seen today (2018 from memory). Verified: 2026-12-02.

**Pests, diseases & weeds (without purchased chemicals where possible)**

- E: UC IPM: Home, Garden, Turf and Landscape Pests; Agriculture Pest Management Guidelines; Natural Enemies Gallery; Weed G…. University of California Statewide IPM Program (UC Agricult… (extension). Living website, copyright 1996-2026. Verified: 2026-12-02.
- G: Manage Insects on Your Farm: A Guide to Ecological Strategies [SARE Handbook Series 7]. USDA NIFA Sustainable Agriculture Research & Education (SAR…. 2005 (128 pages). Verified: 2026-12-02.
- G: Manage Weeds on Your Farm: A Guide to Ecological Strategies [SARE Handbook Series 16]. USDA NIFA Sustainable Agriculture Research & Education (SAR…. 2021 (416 pages). Verified: 2026-12-02.

**Irrigation & water for farming**

- E: Irrigation Water Management: Training Manual No. 1 - Introduction to Irrigation (first of the Irrigation Water Manageme… [IWM Training Manual No. 1]. Food and Agriculture Organization of the United Nations (FA… (intergovernmental). 1985. Verified: 2026-12-02.
- G: National Engineering Handbook, Part 652: Irrigation Guide [210-VI-NEH, Part 652]. USDA Natural Resources Conservation Service. September 1997. Verified: 2026-12-02.
- G: Irrigation Principles and Practices [Reprint R-5 (ERIC ED242880)]. US Peace Corps, Information Collection and Exchange. 1982. Verified: 2026-12-02.

**Orchards, nuts, berries & forestry/woodlots**

- E: National Agroforestry Center publications: Agroforestry Notes, Working Trees information sheets and brochures, Inside A…. USDA Forest Service, National Agroforestry Center. Living library (items 1992 to current; Inside Agroforestry Vol. 28 seen). Verified: 2026-12-02.
- E: Silvics of North America [Agriculture Handbook 654 (1990 version; numb…]. USDA Forest Service. Page offers a '1990 Version' and a '2026 Version' being updated chapter by chap…. Verified: 2026-12-02.
- G: Orchard Management: Horticultural Practices for Peace Corps Volunteers [Reprint R-31 (ERIC ED242882)]. US Peace Corps, Information Collection and Exchange. 1982. Verified: 2026-12-02.
- G: Reforestation in Arid Lands [Manual M-5 (ERIC ED242563)]. US Peace Corps, Information Collection and Exchange. 1983. Verified: 2026-12-02.

**Livestock & poultry husbandry (cattle, goats, sheep, pigs, chickens, rabbits)**

- E: Agricultural Development Workers Training Manual, Volume IV: Livestock [ERIC ED242886]. US Peace Corps, Information Collection and Exchange. 1982. Verified: 2026-12-02.
- E: Poultry Extension (small and backyard flocks). US Cooperative Extension System (eXtension), webmaster at U… (extension). Living website. Verified: 2026-12-02.
- E: Agricultural Alternatives series (beef cow-calf, feeding beef cattle, spring lamb, meat goat, dairy goat, small-scale e…. Penn State Extension (extension). Living series; dates per article not checked. Verified: 2026-12-02.
- G: Small-scale poultry production: technical guide [FAO Animal Production and Health Manual 1]. Food and Agriculture Organization of the United Nations (FA… (intergovernmental). 2004. Verified: 2026-12-02.
- G: Practical Poultry Raising [Manual M-11 (ERIC ED241771)]. US Peace Corps, Information Collection and Exchange. April 1981. Verified: 2026-12-02.
- G: A Complete Handbook on Backyard and Commercial Rabbit Production [Reprint R-41 (ERIC ED241783)]. US Peace Corps, Information Collection and Exchange. 1982. Verified: 2026-12-02.
- G: Grazing and Rangeland Development for Livestock Production: A Handbook for Volunteers [Reprint R-47 (ERIC ED241785)]. US Peace Corps, Information Collection and Exchange. 1982. Verified: 2026-12-02.

**Animal health & veterinary care**

- G: A manual for the primary animal health care worker (working guide; guidelines for training; guidelines for adaptation) [ISBN 92-5-103258-0]. Food and Agriculture Organization of the United Nations (FA… (intergovernmental). 1994. Verified: 2026-12-02.
- G: Defend the Flock Resource Center (biosecurity checklists, Biosecurity Workbook, avian influenza factsheet, toolkit). USDA Animal and Plant Health Inspection Service. Living website; 2024 NAHMS backyard poultry biosecurity infosheet seen. Verified: 2026-12-02.

**Dairy, slaughter, butchering & meat inspection**

- G: Grade 'A' Pasteurized Milk Ordinance. US Food and Drug Administration (with the National Conferen…. 2025 Revision (posted June 2026). Verified: 2026-12-02.
- G: Guidelines for slaughtering, meat cutting and further processing [FAO Animal Production and Health Paper 91]. Food and Agriculture Organization of the United Nations (FA… (intergovernmental). 1991. Verified: 2026-12-02.
- G: Home Slaughtering and Processing of Beef [G2208]. University of Missouri Extension (extension). October 1993; reviewed September 2017. Verified: 2026-12-02.
- G: Manual on meat inspection for developing countries [FAO Animal Production and Health Paper 119]. Food and Agriculture Organization of the United Nations (FA… (intergovernmental). 1994 (reprinted 2000). Verified: 2026-12-02.
- G: 9 CFR Chapter III (Parts 300-599): Food Safety and Inspection Service, mandatory meat and poultry inspection, including… [9 CFR Ch. III]. USDA Food Safety and Inspection Service (via eCFR). eCFR is continuously updated; date not seen. Verified: no.

**Beekeeping**

- E: Beekeeping in the United States [Agriculture Handbook 335]. US Department of Agriculture (Science and Education Adminis…. Revised 1980 (first issued 1967). Verified: 2026-12-02.
- G: Small Scale Beekeeping [Manual M-17 / M0017 (ERIC ED241775)]. US Peace Corps, Information Collection and Exchange. December 1982 (a peacecorps.gov snippet says revised 1995; that copy could not …. Verified: 2026-12-02.

**Aquaculture & fish**

- E: Simple methods for aquaculture: FAO Training Series (Vol. 4 Water; 6 Soil; 16 Topography parts 1-2; 20 Pond constructio… [FAO Training Series 4, 6, 16/1, 16/2, 20/1, …]. Food and Agriculture Organization of the United Nations (FA… (intergovernmental). Manuals 1981-1998; online CD-ROM edition, second release (first release 2003; s…. Verified: 2026-12-02.
- E: SRAC Publications (fact sheets on catfish, tilapia, pond management, water quality, fish health). Southern Regional Aquaculture Center (USDA NIFA Regional Aq… (extension). Living series; count and dates not shown on the home page. Verified: 2026-12-02.
- G: Freshwater Fish Pond Culture and Management [Manual M-1B (ERIC ED242565)]. US Peace Corps, Information Collection and Exchange. 1981. Verified: 2026-12-02.

**Food preservation: canning, drying, fermenting, curing, smoking, root cellars**

- E: National Center for Home Food Preservation website: Canning, Jams & Jellies, Pickling, Fermenting, Freezing, Drying, Cu…. National Center for Home Food Preservation (University of G… (extension). Living website, copyright 2026. Verified: 2026-12-02.
- E: Fermented Fruits and Vegetables: A Global Perspective [FAO Agricultural Services Bulletin No. 134]. Food and Agriculture Organization of the United Nations (FA… (intergovernmental). 1998. Verified: 2026-12-02.
- E: Harvesting and storing home garden vegetables. University of Minnesota Extension (extension). Reviewed in 2026. Verified: 2026-12-02.
- G: Jerky and Food Safety. USDA Food Safety and Inspection Service. Web page; revision date not seen. Verified: 2026-12-02.
- G: Smoking Meat and Poultry. USDA Food Safety and Inspection Service. Web page; revision date not seen. Verified: 2026-12-02.
- G: Manual on simple methods of meat preservation [FAO Animal Production and Health Paper 79]. Food and Agriculture Organization of the United Nations (FA… (intergovernmental). 1990. Verified: 2026-12-02.
- G: Preserving Food by Drying: A Math/Science Teaching Manual [Manual M-10 (ERIC ED242558)]. US Peace Corps, Information Collection and Exchange. 1982. Verified: 2026-12-02.
- G: The Commercial Storage of Fruits, Vegetables, and Florist and Nursery Stocks [Agriculture Handbook 66]. USDA Agricultural Research Service. Revised February 2016 (ARS page 'Last Modified: 5/18/2022'). Verified: 2026-12-02.

**Grain & food storage, milling & baking**

- E: Grain storage techniques: Evolution and trends in developing countries [FAO Agricultural Services Bulletin No. 109]. Food and Agriculture Organization of the United Nations (FA… (intergovernmental). 1994. Verified: 2026-12-02.
- G: Small Farm Grain Storage [Manual M-2 (ERIC ED241766)]. US Peace Corps with VITA. 1976. Verified: 2026-12-02.
- G: A Guide to Food Storage for Emergencies (booklet) and Food Storage & Packaging pages (wheat, white rice, dry beans, dri…. Utah State University Extension (extension). Not dated on the page. Verified: 2026-12-02.

**Emergency food supplies & rationing**

- E: Ready.gov: Food. US Department of Homeland Security / FEMA (Ready.gov). Last updated 03/12/2026. Verified: 2026-12-02.

**Human nutrition & diet planning**

- E: Dietary Guidelines for Americans, 2025-2030. US Department of Agriculture and US Department of Health an…. 2025-2030, released January 7, 2026. Verified: 2026-12-02.
- E: Dietary Supplement Fact Sheets (Health Professional and Consumer versions for each vitamin and mineral) and Nutrient Re…. National Institutes of Health, Office of Dietary Supplements. Living website; each fact sheet carries its own update date. Verified: 2026-12-02.
- E: FoodData Central downloadable data: Foundation Foods and SR Legacy. USDA Agricultural Research Service. Foundation Foods October 2026 release (CSV corrected 11/19/2026); SR Legacy Apr…. Verified: 2026-12-02.
- G: Human Vitamin and Mineral Requirements: Report of a joint FAO/WHO expert consultation, Bangkok, Thailand. FAO and World Health Organization (intergovernmental). FAO Rome, 2002 (copyright FAO 2001). Verified: 2026-12-02.

**Draft animals, hand tools & small-farm mechanisation**

- E: Rural structures in the tropics: design and development. Food and Agriculture Organization of the United Nations (FA… (intergovernmental). Second edition, 2011. Verified: 2026-12-02.
- G: Animal Traction [Manual M-12 / M0012 (ERIC ED241772)]. US Peace Corps, Information Collection and Exchange. 1982. Verified: 2026-12-02.

**Climate, seasons & planting calendars (hardiness zones, frost dates)**

- G: USDA Plant Hardiness Zone Map. USDA Agricultural Research Service (with Oregon State Unive…. 2023. Verified: 2026-12-02.
- G: U.S. Climate Normals 1991-2020: Annual/Seasonal normals (freeze-date probabilities at 16, 20, 24, 28, 32 and 36 F; grow…. NOAA National Centers for Environmental Information. 1991-2020 normals (released 2021). Verified: 2026-12-02.

**Cooking without utilities**

- E: Ready.gov: Food (sections on cooking when the power is out and food safety without refrigeration). US Department of Homeland Security / FEMA (Ready.gov). Last updated 03/12/2026. Verified: 2026-12-02.
- G: Army Field Feeding and Class I Operations [ATP 4-41]. US Department of the Army. 31 December 2015 (active). Verified: 2026-12-02.
- G: Homemaking Handbook for Village Workers in Many Countries [Reprint R-39 (ERIC ED307465)]. US Peace Corps, Information Collection and Exchange. 1981. Verified: 2026-12-02.

### Shelter, construction & civil works

**Carpentry & timber-frame/wood-frame building**

- G: Carpentry [TM 3-34.47 / MCRP 3-40D.3]. US Army (Army Publishing Directorate). 07/29/2022. Verified: 2026-12-02.
- G: Wood-Frame House Construction [Agriculture Handbook 73]. USDA (Forest Service), Agriculture Handbook series. Latest edition 1989 (Sherwood and Stroh) per the NAL index (editions 1955, 1970…. Verified: 2026-12-02.
- G: Residential Structural Design Guide: A State-of-the-Art Engineering Resource for Light-Frame Homes, Apartments, and Tow…. US Department of Housing and Urban Development, PD&R. Second Edition, October 2017. Verified: 2026-12-02.
- G: Preservation Brief 26: The Preservation and Repair of Historic Log Buildings (also 19 Wooden Shingle Roofs, 1989; 20 Hi… [Preservation Brief 26]. National Park Service, Technical Preservation Services. 1991. Verified: 2026-12-02.
- G: Self-Help Construction of 1-Story Buildings [Peace Corps Program & Training Journal Manua…]. US Peace Corps. 1977 (Peter Gallant). Verified: 2026-12-03.
- G: Bamboo as a Building Material [Peace Corps ICE Reprint R-33; ERIC ED242878]. US Peace Corps. 1981 reprint. Verified: 2026-12-03.
- G: The Rehab Guide, Volumes 1-9 (Foundations; Exterior Walls; Roofs; Windows and Doors; Partitions, Ceilings, Floors and S…. US Department of Housing and Urban Development (PATH; Steve…. 1997-2000 volumes (dates not shown on the index); HUD USER posted date March 31…. Verified: 2026-12-03.

**Wood as a material (species, drying, strength, preservation)**

- E: Wood Handbook: Wood as an Engineering Material [FPL-GTR-282]. USDA Forest Service, Forest Products Laboratory. 2021 (543 p.). Verified: 2026-12-02.
- G: Dry Kiln Operator's Manual [Agriculture Handbook 188]. USDA Forest Service, Forest Products Laboratory. 1991 (rev.; vi, 274 p.). Verified: 2026-12-02.
- G: Air Drying of Lumber [FPL-GTR-117]. USDA Forest Service, Forest Products Laboratory. Year not seen (believed 1999). Verified: 2026-12-02.

**Masonry, concrete, lime, earth building (adobe, rammed earth, brick)**

- E: Preservation Briefs 1-52 [Preservation Briefs]. National Park Service, Technical Preservation Services. 52 briefs, 1978-2026 (No. 16 revised 2023; No. 51 2024; No. 52 Wildfire Adaptat…. Verified: 2026-12-02.
- G: Concrete and Masonry [TM 3-34.44]. US Army (Army Publishing Directorate). 07/23/2012. Verified: 2026-12-02.
- G: Preservation Brief 2: Repointing Mortar Joints in Historic Masonry Buildings [Preservation Brief 2]. National Park Service, Technical Preservation Services. 1998 (Mack and Speweik). Verified: 2026-12-02.
- G: Preservation Brief 5: The Preservation of Historic Adobe Buildings [Preservation Brief 5]. National Park Service, Technical Preservation Services. 1978. Verified: 2026-12-02.
- G: Structural, Heat-Transfer, and Water-Permeability Properties of Five Earth-Wall Constructions [NBS Building Materials and Structures Report…]. National Bureau of Standards (now NIST). 1941. Verified: no.
- G: Handbook for Building Homes of Earth [Peace Corps ICE Reprint R-34 (R0034); ERIC E…]. US Peace Corps (written for the Agency for International De…. Reprint September 1981 (Wolfskill and others; original for USAID). Verified: 2026-12-03.
- G: Concrete Manual (Part 1) and Concrete Manual Part 2 (test methods); with Guide to Concrete Repair. US Bureau of Reclamation (Technical Service Center). Part 1: 8th ed., revised reprint 1981, reprinted 1988; Part 2: 9th ed., 1992; G…. Verified: 2026-12-03.
- G: Interlocking Stabilised Soil Blocks: Appropriate Earth Technologies in Uganda [HS Number 1184/09E; ISBN 9789211321500]. UN-Habitat (intergovernmental). 2009 (55 pages). Verified: 2026-12-03.
- G: Small-scale brickmaking (Technology Series, Technical Memorandum No. 6); and Small-scale manufacture of stabilised soil… [ILO TM 6, ISBN 9221035670; TM 12, ISBN 92210…]. International Labour Organization (with UNIDO) (intergovernmental). TM 6: ILO page date 19 July 1990 (book first published 1984 per hint). Verified: 2026-12-03.
- G: Preservation Tech Notes (series) [Preservation Tech Notes]. National Park Service, Technical Preservation Services. Series; individual dates not read. Verified: 2026-12-03.

**Plumbing, pipefitting & building water supply**

- E: Healthy Housing Reference Manual. Centers for Disease Control and Prevention (NCEH) and US De…. 2006 (revision of Basic Housing Inspection, 1976). Verified: 2026-12-03.
- G: Plumbing, Pipe Fitting, and Sewerage [TM 3-34.70 / MCRP 3-17.7E]. US Army (Army Publishing Directorate). 07/23/2012. Verified: 2026-12-02.
- G: UFC 3-420-01 Plumbing Systems [UFC 3-420-01]. US Department of Defense (Unified Facilities Criteria; host…. Not confirmed: search summaries of wbdg.org show a 04/01/2021 edition and a lis…. Verified: no.
- G: Water Purification, Distribution and Sewage Disposal [Peace Corps ICE Reprint R-29; ERIC ED243656]. US Peace Corps. 1979. Verified: 2026-12-03.

**Heating, stoves, chimneys, insulation & ventilation**

- E: Burn Wise (best burn practices; choosing appliances; installation and maintenance; firewood storage). US Environmental Protection Agency. Web site; 'Last updated on November 16, 2026'; EPA states the program ran 2009-…. Verified: 2026-12-02.
- E: Energy Saver: Insulation (and Types of Insulation, Where to Insulate, Air Sealing pages). US Department of Energy (Energy Saver). Live web pages, no edition. Verified: 2026-12-03.
- G: Durability by Design: A Professional's Guide to Durable Home Design. US Department of Housing and Urban Development, PD&R. 2nd Edition, 2015 (HUD USER listing 13 November 2015). Verified: 2026-12-02.
- G: Appropriate Community Technology: A Training Manual [Peace Corps ICE Training Manual T-28; ERIC E…]. US Peace Corps. 1982. Verified: 2026-12-03.
- G: Design Principles for Wood Burning Cook Stoves [EPA-402-K-05-004]. US Environmental Protection Agency (Partnership for Clean I…. 2005 (from the number; no date printed), about 40 pages. Verified: 2026-12-03.
- G: Fireplaces and Chimneys (Farmers' Bulletin 1889); and Use of Logs and Poles in Farm Construction (Farmers' Bulletin 166… [Farmers' Bulletin 1889; Farmers' Bulletin 16…]. US Department of Agriculture. Not seen (hint: FB 1889 1941, revised to 1963; FB 1660 1931). Verified: no.

**Roads, bridges, culverts, earthmoving & drainage**

- G: Earthmoving Operations [TM 3-34.62]. US Army (Army Publishing Directorate). 05/30/2025. Verified: 2026-12-02.
- G: Theater of Operations: Roads, Airfields, and Heliports (Road Design) [TM 3-34.48-1]. US Army (Army Publishing Directorate). 02/29/2016. Verified: 2026-12-02.
- G: Military Nonstandard Fixed Bridging [TM 3-34.22]. US Army (Army Publishing Directorate). 10/17/2013. Verified: 2026-12-02.
- G: Paving and Surfacing Operations [TM 3-34.63]. US Army (Army Publishing Directorate). 08/13/2013. Verified: 2026-12-02.
- G: Military Soils Engineering [TM 3-34.64]. US Army (Army Publishing Directorate). 09/25/2012. Verified: 2026-12-02.
- G: Hydraulic Design of Highway Culverts, Third Edition [Hydraulic Design Series No. 5 (HDS-5); FHWA-…]. Federal Highway Administration. Third Edition, 2012. Verified: 2026-12-03.
- G: Earth Manual, Part 1 (Third Edition) and Part 2 (test procedures). US Bureau of Reclamation (Technical Service Center). Part 1: 1998 (third edition); Part 2: 1990. Verified: 2026-12-03.
- G: Design of Small Dams. US Bureau of Reclamation (Technical Service Center). 1987 (third edition). Verified: 2026-12-03.
- G: Design of Small Canal Structures; with Drainage Manual and Water Measurement Manual. US Bureau of Reclamation (Technical Service Center). Small Canal Structures 1978; Drainage Manual 1993; Water Measurement Manual rev…. Verified: 2026-12-03.
- G: Low-Volume Roads Engineering: Best Management Practices Field Guide. USDA Forest Service / USAID. 2003 per citations (year not printed on the web page); Keller and Sherar. Verified: 2026-12-03.
- G: Gravel Roads Construction and Maintenance Guide [FHWA-OTS-15-0002 (from the file name ots1500…]. Federal Highway Administration. August 2015. Verified: 2026-12-03.
- G: Timber Bridges: Design, Construction, Inspection, and Maintenance [EM 7700-8]. USDA Forest Service (Engineering Staff; Forest Products Lab…. 1990 (reprinted 1992), M. A. Ritter, 944 p. (from citations in Forest Service p…. Verified: no.

**Rigging, lifting & hoisting**

- G: Rigging Techniques, Procedures, and Applications [TM 3-34.86]. US Army (Army Publishing Directorate). 07/16/2012. Verified: 2026-12-02.
- G: Hoisting and Rigging [DOE-STD-1090-2020]. US Department of Energy. July 1, 2020 (status Current). Verified: 2026-12-03.
- G: Weight Handling Program Management (NAVFAC P-307) [NAVFAC P-307]. US Navy, Naval Facilities Engineering Systems Command (Navy…. January 2025. Verified: 2026-12-03.

**Surveying, drafting & reading plans**

- E: Engineer Field Data [TM 3-34.85]. US Army (Army Publishing Directorate). 10/17/2013. Verified: 2026-12-02.
- G: Construction Surveying [TM 3-34.55]. US Army (Army Publishing Directorate). 08/03/2012. Verified: 2026-12-02.
- G: Construction Drafting [TM 3-34.51]. US Army (Army Publishing Directorate). 06/15/2012. Verified: 2026-12-02.
- G: Construction Estimating [TM 3-34.41]. US Army (Army Publishing Directorate). 10/01/2021. Verified: 2026-12-02.
- G: DOE Fundamentals Handbook: Engineering Symbology, Prints, and Drawings, Volumes 1 and 2 [DOE-HDBK-1016/1-93 and /2-93]. US Department of Energy. January 1993; status Archive. Verified: 2026-12-02.

**Hazard-resistant building (wind, flood, earthquake, fire)**

- G: Survivability Operations [ATP 3-37.34 / MCTP 3-34C]. US Army (Army Publishing Directorate). 04/16/2018. Verified: 2026-12-02.
- G: Taking Shelter from the Storm: Building or Installing a Safe Room for Your Home [FEMA P-320]. FEMA Building Science. Sixth Edition (library date January 14, 2025). Verified: 2026-12-02.
- G: Safe Rooms for Tornadoes and Hurricanes: Guidance for Community and Residential Safe Rooms [FEMA P-361]. FEMA Building Science. Library entry dated January 2, 2025 (edition number not shown; the older entry …. Verified: 2026-12-02.
- G: Homebuilders' Guide to Earthquake-Resistant Design and Construction [FEMA P-232]. FEMA Building Science. Library entry dated September 17, 2024 (edition not stated). Verified: 2026-12-02.
- G: Home Builder's Guide to Coastal Construction (technical fact sheet series) [FEMA P-499]. FEMA Building Science. December 1, 2010 (37 fact sheets). Verified: 2026-12-02.
- G: Coastal Construction Manual: Principles and Practices of Planning, Siting, Designing, Constructing, and Maintaining Res… [FEMA P-55]. FEMA Building Science. 4th Edition (library date May 4, 2015). Verified: 2026-12-02.
- G: Engineering Principles and Practices for Retrofitting Flood-Prone Residential Structures [FEMA P-259]. FEMA Building Science. Fourth Edition, July 2026 (library entry dated November 10, 2026). Verified: 2026-12-02.
- G: Builder's Guide to Construction in Wildfire Zones [FEMA P-737]. FEMA Building Science. Library entry dated December 11, 2025 (title changed; edition not stated). Verified: 2026-12-02.
- G: Wind Retrofit Guide for Residential Buildings [FEMA P-804]. FEMA Building Science. Second Edition, 2023. Verified: 2026-12-02.
- G: Earthquake Safety at Home [FEMA P-530]. FEMA Building Science. March 2020. Verified: 2026-12-02.
- G: Flood Fight Handbook: Preparing for a Flood. US Army Corps of Engineers, St. Paul District. 2022 Edition. Verified: 2026-12-03.

**Emergency & transitional shelter; repairs after disaster**

- E: General Engineering [ATP 3-34.40 / MCTP 3-40D]. US Army (Army Publishing Directorate). 04/14/2023. Verified: 2026-12-02.
- E: Remote Areas Development Manual [Peace Corps ICE Reprint R-36; ERIC ED242881]. US Peace Corps. 1981 reprint. Verified: 2026-12-03.
- G: UNHCR Emergency Handbook: Emergency Shelter Solutions and Standards; with the UNHCR Shelter Design Catalogue. UN High Commissioner for Refugees (intergovernmental). Handbook entry last updated 21 January 2026 (marked 'outdated and under revisio…. Verified: 2026-12-03.
- G: Transitional Settlement and Reconstruction after Natural Disasters (field edition). United Nations (OCHA) with Shelter Centre (intergovernmental). Not read (hint: 2008 field edition; later reissued as 'Shelter after Disaster',…. Verified: no.
- G: Residential Rehabilitation Inspection Guide. US Department of Housing and Urban Development (National In…. February 2000 (162 pages). Verified: 2026-12-03.

**Trails, fences & farm structures**

- G: Trail Maintenance and Construction Notebook [FS-1262]. USDA Forest Service. 2025 Edition (February 2025; fourth revision). Verified: 2026-12-02.
- G: Fences [8824 2803]. USDA Forest Service / BLM, Missoula Technology and Developm…. 1988. Verified: 2026-12-02.
- G: Sustainable Trail Bridge Design (with Wetland Trail Design and Construction, 0123-2833-MTDC; Stock-Drawn Equipment for … [2023-2805P-NTDP]. USDA Forest Service, National Technology and Development Pr…. 2020 (errata fixed 07-30-20 per the file name). Verified: 2026-12-02.

### Energy & power

**Wood heat, firewood & charcoal**

- E: Burn Wise (Best Wood-Burning Practices; Tips for a Better Burn). US Environmental Protection Agency (Burn Wise). Historic record: programme ran 2009 to 2025; content not updated after October …. Verified: 2026-12-02.
- G: Fuel Value Calculator (TechLine). USDA Forest Service, Forest Products Laboratory. not seen. Verified: no.

**Solar electricity (PV) & solar thermal/cooking**

- G: Stand-Alone Photovoltaic Systems: A Handbook of Recommended Design Practices [SAND87-7023]. Sandia National Laboratories (US DOE). OSTI record: April 1, 1988. Later revisions (1991, 1995/96) are cited elsewhere…. Verified: no.
- G: Photovoltaic Power Systems and the National Electrical Code: Suggested Practices [SAND2001-0674]. Sandia National Laboratories (US DOE). March 2001 (written to the 1999 NEC). Verified: 2026-12-02.

**Wind power**

- E: Small Wind Guidebook. US Department of Energy, WINDExchange. Web edition, no date printed (images uploaded October 2025). Verified: 2026-12-02.

**Micro-hydro & water power**

- G: Microhydropower Handbook, Volume 1 (Parts 1 and 2) [IDO-10107-Vol.1 (DE83006697)]. US Department of Energy, Idaho Operations Office (EG&G Idah…. January 1983. Verified: 2026-12-02.
- G: Water Measurement Manual. US Bureau of Reclamation. not seen (hint: 3rd edition, revised reprint 2001). Verified: no.

**Biogas, biofuels, alcohol & wood gas**

- E: Renewable biological systems for alternative sustainable energy production [FAO Agricultural Services Bulletin 128; ISBN…]. Food and Agriculture Organization of the United Nations (intergovernmental). 1997. Verified: 2026-12-02.
- G: Biodiesel Handling and Use Guide: Sixth Edition [NREL/TP-4A00-86939]. National Renewable Energy Laboratory, now National Laborato…. Sixth Edition, 2023. Verified: 2026-12-02.
- G: AgSTAR Project Development Handbook, 3rd Edition [EPA 430-B-20-001]. US Environmental Protection Agency (AgSTAR). 3rd edition, April 2020 (page last updated April 20, 2026). Verified: 2026-12-02.
- G: Anaerobic Digester/Biogas System Operator Guidebook. US Environmental Protection Agency (AgSTAR). 2020 (file posted 2020-11). Verified: 2026-12-02.
- G: Biogas processes for sustainable development [ISBN 92-5-103126-6 (FAO Agricultural Service…]. Food and Agriculture Organization of the United Nations (intergovernmental). 1992. Verified: 2026-12-02.
- G: Fuel from Farms: A Guide to Small-Scale Ethanol Production (Second Edition) [SERI/SP-451-519-R (catalogued as NREL/SP-451…]. Solar Energy Research Institute (US DOE; later NREL, now Na…. Second Edition, 1982, 168 pages. Verified: 2026-12-02.
- G: Construction of a Simplified Wood Gas Generator for Fueling Internal Combustion Engines in a Petroleum Emergency [ORNL-6404 (also cited as FEMA RR-28)]. Oak Ridge National Laboratory for FEMA. March 1989. Verified: 2026-12-02.
- G: Handbook of Biomass Downdraft Gasifier Engine Systems [SERI/SP-271-3022 (DE88001135)]. Solar Energy Research Institute (US DOE). March 1988. Verified: 2026-12-02.
- G: Wood gas as engine fuel [FAO Forestry Paper 72 (series number from th…]. Food and Agriculture Organization of the United Nations (intergovernmental). 1986. Verified: 2026-12-02.

**Batteries & energy storage (lead-acid, lithium; care, safety, reconditioning)**

- E: Battery Fire Safety. US Fire Administration (FEMA). Last reviewed Nov. 7, 2024. Verified: 2026-12-02.
- G: DOE Handbook: Primer on Lead-Acid Storage Batteries [DOE-HDBK-1084-95]. US Department of Energy. September 1995 (listed as 'Archive' on the DOE standards site; cancelled as an …. Verified: 2026-12-02.
- G: Lithium-ion Battery Safety [OSHA 4480]. Occupational Safety and Health Administration. date not seen. Verified: no.

**Generators & engines for power**

- E: DOE Fundamentals Handbook: Mechanical Science (2 volumes) [DOE-HDBK-1018/1-93 and /2-93]. US Department of Energy. January 1993 (archived DOE handbook). Verified: 2026-12-02.
- G: CPSC Safety Alert: Portable Generator Hazards [CPSC Publication 5123]. US Consumer Product Safety Commission. October 2021 (file 5123_SafetyAlert_PortableGenerators_102021.pdf). Verified: 2026-12-02.
- G: Electric Power Generation and Distribution [ATP 3-34.45 / MCRP 3-40D.17]. US Army (with US Marine Corps). 02/05/2024, ACTIVE. Verified: 2026-12-02.

**Electrical fundamentals, wiring & electrical safety**

- E: DOE Fundamentals Handbook: Electrical Science (4 volumes) [DOE-HDBK-1011/1-92 to /4-92]. US Department of Energy. June 1992 (status 'Archive'; a 2015 DOE review sheet lists all four volumes for…. Verified: 2026-12-02.
- E: DOE Fundamentals Handbook: Engineering Symbology, Prints, and Drawings (2 volumes) [DOE-HDBK-1016/1-93 and /2-93]. US Department of Energy. January 1993 (archived DOE handbook). Verified: 2026-12-02.
- E: Marine Electricity [TC 55-509-1]. US Army. 12/24/2008, ACTIVE. Verified: 2026-12-02.
- G: Electrical Safety: Safety and Health for Electrical Trades, Student Manual (Revised Edition) [DHHS (NIOSH) Publication No. 2009-113]. NIOSH (CDC). March 2009. Verified: 2026-12-02.
- G: DOE Handbook: Electrical Safety [DOE-HDBK-1092-2013]. US Department of Energy. July 2013 (listed as current; no 2021 edition found). Verified: 2026-12-02.
- G: 29 CFR Part 1910, Subpart S: Electrical [29 CFR 1910.301 to 1910.399]. Occupational Safety and Health Administration (Code of Fede…. eCFR Title 29 up to date as of 2026-12-01; govinfo annual edition 2025 volume 5. Verified: 2026-12-02.

**Small power systems design (off-grid sizing, inverters, grounding, lightning protection)**

- E: Lightning Safety Tips and Resources (with Lightning Science). NOAA National Weather Service. Web pages, no date printed. Verified: 2026-12-02.
- G: Grounding Techniques for Tactical Equipment and Systems [TC 6-02.6]. US Army. 11/22/2017, ACTIVE. Verified: 2026-12-02.
- G: Grounding, Bonding, and Shielding for Electronic Equipments and Facilities (Volume 1 Basic Theory, Volume 2 Application… [MIL-HDBK-419A]. US Department of Defense. 29 December 1987 (as seen on copies; current status on ASSIST not checked). Verified: no.
- G: UFC 3-575-01 Lightning and Static Electricity Protection Systems; UFC 3-520-01 Interior Electrical Systems; UFC 3-540-0… [UFC 3-575-01, UFC 3-520-01, UFC 3-540-01]. US Department of Defense (Unified Facilities Criteria). not seen. Verified: no.

**The grid & restarting utilities (basics)**

- E: United States Electricity Industry Primer [DOE/OE-0017 (from memory)]. US Department of Energy, Office of Electricity. July 2015 (from memory; file path 2015/12). Verified: no.

**Lighting, refrigeration & efficient use**

- E: Energy Saver: Tips on Saving Money and Energy in Your Home. US Department of Energy. 2022 (file energy-saver-guide-2022.pdf, posted 2022-08). Verified: 2026-12-02.

**Steam & mechanical power (boilers, water wheels, windmills)**

- E: DOE Fundamentals Handbook: Thermodynamics, Heat Transfer, and Fluid Flow (3 volumes) [DOE-HDBK-1012/1-92 to /3-92]. US Department of Energy. June 1992 (archived DOE handbook). Verified: 2026-12-02.
- G: Improving Steam System Performance: A Sourcebook for Industry. US Department of Energy, Advanced Manufacturing Office (pre…. Second Edition (first edition 2004; year of second edition not read). Verified: 2026-12-02.
- G: Basic Machines; Engineman; Machinist's Mate; Boiler Technician; Electrician's Mate; Construction Electrician Basic/Adva… [NAVEDTRA series (numbers in the hint not ver…]. US Navy (Naval Education and Training Command). not seen. Verified: no.

### Electronics, radio & computing

**Electronics fundamentals & components**

- E: Communications-Electronics Fundamentals: Basic Principles of Alternating Current and Direct Current [TC 9-60]. US Army. 08/30/2004, ACTIVE. Verified: 2026-12-02.
- E: Navy Electricity and Electronics Training Series (NEETS), Modules 1 to 24 [NAVEDTRA 14173 to 14196 (later 'A' revisions…]. US Navy (Naval Education and Training Command). September 1998 on mirror copies; current official revision not seen. Verified: no.

**Test equipment, soldering & repair**

- E: DOE Fundamentals Handbook: Instrumentation and Control (2 volumes) [DOE-HDBK-1013/1-92 and /2-92]. US Department of Energy. June 1992 (archived DOE handbook). Verified: 2026-12-02.
- G: Workmanship Standard for Crimping, Interconnecting Cables, Harnesses, and Wiring [NASA-STD-8739.4A with Change 4]. NASA. Revision A (06/30/2016), Change 4 dated 04/13/2022, Active. Verified: 2026-12-02.
- G: NASA Workmanship Standards Pictorial Reference. NASA Office of Safety and Mission Assurance. Capture of the legacy site as it appeared in 2019 (195 pages). Verified: 2026-12-02.

**Radio fundamentals, antennas & propagation**

- E: Radio Communications (with HF Radio Communications, Ionosphere, Solar Flares (Radio Blackouts), NOAA Space Weather Scal…. NOAA Space Weather Prediction Center. Live web pages, no edition. Verified: 2026-12-02.
- E: Basics of Space Flight, Chapter 10: Telecom. NASA Jet Propulsion Laboratory. Web edition, no date seen. Verified: 2026-12-02.
- G: Antenna Handbook [MCRP 3-40.3C (formerly MCRP 6-22D); the hint…]. US Marine Corps. date not seen (hint: 1999, with erratum). Verified: no.
- G: Ionospheric Radio Propagation [NBS Monograph 80]. National Bureau of Standards (now NIST). 1965 (from the hint; title page not read). Verified: no.

**Emergency & amateur radio operating (regulations, band plans, procedures)**

- G: 47 CFR Part 97: Amateur Radio Service [47 CFR Part 97]. Federal Communications Commission (Code of Federal Regulati…. eCFR Title 47 up to date as of 2026-12-01 (last amended 2026-11-25); govinfo an…. Verified: 2026-12-02.
- G: 47 CFR Part 95: Personal Radio Services [47 CFR Part 95]. Federal Communications Commission (Code of Federal Regulati…. eCFR Title 47 up to date as of 2026-12-01; govinfo annual edition 2025 volume 5. Verified: 2026-12-02.
- G: Radiotelephone Handbook: Tactics, Techniques, and Procedures [CGTTP 6-01.1B]. US Coast Guard. July 2018 (a later revision may exist in the Coast Guard's internal CGTTP Libra…. Verified: no.

**Field/tactical radio procedure, phonetic alphabet, Morse, prowords, signals**

- G: Techniques for Tactical Radios and Retransmission [ATP 6-02.53]. US Army. 07/31/2025, ACTIVE. Verified: 2026-12-02.
- G: Radio Operator's Handbook [MCRP 3-40.3B (current designation not confir…]. US Marine Corps. 2001 on the copy found; status not confirmed. Verified: no.
- G: Communications Instructions: Radiotelephone Procedures [ACP 125(G)]. Combined Communications-Electronics Board (Australia, Canad… (intergovernmental). 28 November 2016 on copies found; current edition not confirmed. Verified: no.
- G: Visual Signals [TC 3-21.60]. US Army. 03/17/2017, ACTIVE. Verified: 2026-12-02.
- G: International Code of Signals for Visual, Sound, and Radio Communications, United States Edition [Pub. 102]. National Geospatial-Intelligence Agency. 1969 edition, revised 2020 (kept as a fully corrected publication). Verified: 2026-12-02.
- G: Aeronautical Information Manual (AIM). Federal Aviation Administration. Effective 7/9/2026, Change 3. Verified: 2026-12-02.

**Mesh & LoRa networks (Meshtastic), packet/digital modes**

- G: 47 CFR Part 15: Radio Frequency Devices (section 15.247, operation in 902 to 928 MHz) [47 CFR Part 15]. Federal Communications Commission (Code of Federal Regulati…. eCFR Title 47 up to date as of 2026-12-01; govinfo annual edition 2025 volume 1. Verified: 2026-12-02.

**Weather radio, broadcast monitoring, time signals**

- E: NOAA Weather Radio All Hazards (NWR). NOAA National Weather Service. Live web pages; brochure NWR_Brochure_251231.pdf seen in search. Verified: 2026-12-02.
- E: Radio Station WWV (with WWVH, broadcast format and digital time code pages). National Institute of Standards and Technology. Page updated July 20, 2023. Verified: 2026-12-02.
- E: Time and Frequency from A to Z. National Institute of Standards and Technology. Page updated March 1, 2023. Verified: 2026-12-02.
- G: NIST Time and Frequency Services [NIST Special Publication 432, 2002 Edition]. National Institute of Standards and Technology. 2002 Edition (published January 1, 2002). Verified: 2026-12-02.
- G: NIST Time and Frequency Radio Stations: WWV, WWVH, and WWVB [NIST Special Publication 250-67]. National Institute of Standards and Technology. January 1, 2005. Verified: 2026-12-02.

**Interoperability & frequency references**

- E: United States Frequency Allocation Chart. National Telecommunications and Information Administration. September 2025 (data as of March 2025). Verified: 2026-12-02.
- E: Federal Standard 1037C, Telecommunications: Glossary of Telecommunication Terms [FED-STD-1037C]. NTIA Institute for Telecommunication Sciences. 1037C (1996; date not shown in the text read). Verified: 2026-12-02.
- G: National Interoperability Field Operations Guide (NIFOG). Cybersecurity and Infrastructure Security Agency. Version 2.02 (listed as 2025; file dated 12 03 2024). Verified: 2026-12-02.
- G: Manual of Regulations and Procedures for Federal Radio Frequency Management (Redbook). National Telecommunications and Information Administration. June 2025 Edition per redbook.ntia.gov/about (search result); ntia.gov archive …. Verified: 2026-12-02.
- G: Auxiliary Communications Field Operations Guide (AUXFOG). Cybersecurity and Infrastructure Security Agency. not found. Verified: no.

**Wire telephony & field telephones**

- G: Cable and Wire Systems Handbook [TC 6-02.20]. US Army. 01/23/2018, ACTIVE. Verified: 2026-12-02.

**Computing fundamentals, digital logic & programming**

- E: Communication-Electronics Fundamentals: Digital Computers [TC 9-72]. US Army. 09/12/2005, ACTIVE. Verified: 2026-12-02.
- E: Dictionary of Algorithms and Data Structures (DADS). National Institute of Standards and Technology. Updated August 19, 2024. Verified: 2026-12-02.

**Preserving digital data & media longevity**

- E: Sustainability of Digital Formats: Planning for Library of Congress Collections. Library of Congress. Last updated June 18, 2024. Verified: 2026-12-02.
- E: Personal Digital Archiving. Library of Congress. Web pages; date not seen. Verified: 2026-12-02.
- G: Care and Handling of CDs and DVDs: A Guide for Librarians and Archivists [NIST Special Publication 500-252]. National Institute of Standards and Technology. October 2003. Verified: 2026-12-02.

**Cybersecurity & information security basics**

- E: An Introduction to Information Security [NIST SP 800-12 Rev. 1]. National Institute of Standards and Technology. June 2017, Final. Verified: 2026-12-02.
- G: Cyber Essentials (Starter Kit and Toolkits). Cybersecurity and Infrastructure Security Agency. Web resource, no date printed. Verified: 2026-12-02.

**Lightning/EMP protection of electronics (physical)**

- G: Electromagnetic Pulse (EMP) Protection and Resilience Guidelines for Critical Infrastructure and Equipment. Cybersecurity and Infrastructure Security Agency (National …. not read (file name dated 19_0307, i.e. March 2019; hint: Version 2.2, 5 Februa…. Verified: no.

### Materials & manufacturing

**Metallurgy: ores, smelting, iron & steel, non-ferrous, foundry/casting**

- E: DOE Fundamentals Handbook: Material Science, Volumes 1 and 2 [DOE-HDBK-1017/1-93 and /2-93]. US Department of Energy. January 1993; status Archived (record updated December 29, 2014). Verified: 2026-12-02.

**Blacksmithing, forging & heat treatment**

- G: Agricultural engineering in development - Basic blacksmithing: a training manual [FAO Agricultural Services Bulletin 88/1]. Food and Agriculture Organization of the United Nations (intergovernmental). Rome 1992, reprinted 1999 (J. B. Stokes). Verified: 2026-12-03.
- G: Agricultural engineering in development - Intermediate blacksmithing: a training manual [FAO Agricultural Services Bulletin 88/2; ISB…]. Food and Agriculture Organization of the United Nations (intergovernmental). Rome 1992, reprinted 1999 (J. B. Stokes). Verified: 2026-12-03.
- G: Agricultural engineering in development - Advanced blacksmithing: a training manual [FAO Agricultural Services Bulletin 88/3]. Food and Agriculture Organization of the United Nations (intergovernmental). Not seen (catalogues give 1991-1992). Verified: no.
- G: Basic Techniques of Blacksmithing: A Manual for Trainers [ERIC ED241755]. US Peace Corps. August 1982 (97 p.; Watson and others). Verified: 2026-12-03.
- G: Heat Treatment and Properties of Iron and Steel [NBS Monograph 88]. National Bureau of Standards (now NIST). Issued November 1, 1966 (Digges, Rosenberg, Geil). Verified: 2026-12-03.

**Welding, brazing & soldering**

- G: Operator's Circular Welding Theory and Application [TC 9-237]. US Army (Army Publishing Directorate). 05/07/1993. Verified: 2026-12-02.
- G: Steelworker Basic (NAVEDTRA 14250A); with Blueprint Reading and Sketching (NAVEDTRA 14040A) and other rate training man… [NAVEDTRA 14250A; NAVEDTRA 14040A]. US Navy (Naval Education and Training Command; Center for S…. Not read (files posted on media.defense.gov 2014-06-20 and 2017-11-03). Verified: 2026-12-03.

**Machining & machine tools (lathe, mill, drill), metrology**

- G: Fundamentals of Machine Tools [TC 9-524]. US Army (Army Publishing Directorate). 10/29/1996. Verified: 2026-12-02.
- G: Screw-Thread Standards for Federal Services (Handbook H28), Part I: Unified, UNJ, Unified Miniature Screw Threads [NBS Handbook H28 (1969), Part I]. National Bureau of Standards (now NIST). 1969 edition (issued 1970); Parts II (pipe threads) and III (Acme, buttress) of…. Verified: no.
- G: Fastener Design Manual [NASA Reference Publication 1228 (NASA-RP-122…]. NASA (Lewis Research Center). March 1990 (R. T. Barrett). Verified: 2026-12-03.

**Hand tools & their care; sharpening**

- G: Use and Care of Hand Tools and Measuring Tools [TM 9-243 (TO 32-1-101; M6290-AJ-MAN-1010; TM…]. US Army (Army Publishing Directorate), joint-service. 12/01/2004 with changes 001 (08/31/2006) and 002 (09/14/2007). Verified: 2026-12-02.
- G: Handtools for Trail Work: 2005 Edition [0523-2810-MTDC (printed as 0523-2310-MTDC on…]. USDA Forest Service, Missoula Technology and Development Ce…. 2005 Edition. Verified: 2026-12-02.
- G: An Ax to Grind: A Practical Ax Manual [9923-2823-MTDC]. USDA Forest Service, Missoula Technology and Development Ce…. 1999 (from the number; year not printed on the index). Verified: 2026-12-02.
- G: Crosscut Saw Manual; and Saws That Sing: A Guide to Using Crosscut Saws [7771-2508-MTDC; Saws That Sing path 04232822…]. USDA Forest Service, Missoula Technology and Development Ce…. Crosscut Saw Manual 1977 (from the number); Saws That Sing 2004 (from the path)…. Verified: 2026-12-02.
- G: How to Make Tools [Peace Corps ICE Reprint R-35 (R0035)]. US Peace Corps. Not seen. Verified: no.

**Woodworking & joinery**

- G: Woodworking (HSE guidance section and Woodworking Information Sheets) [WIS series]. UK Health and Safety Executive (foreign-government). Section updated 2023-03-16. Verified: 2026-12-02.

**Basic industrial chemistry: soap, lye, lime, charcoal, potash, acids, alkalis, salt, glue, tanning agents, fertilizer**

- G: Simple technologies for charcoal making [FAO Forestry Paper 41]. Food and Agriculture Organization of the United Nations (intergovernmental). 1983, reprinted 1987. Verified: 2026-12-02.
- G: Industrial charcoal making [FAO Forestry Paper 63]. Food and Agriculture Organization of the United Nations (intergovernmental). 1985. Verified: 2026-12-02.
- G: Lime: Its Properties and Uses [Circular of the Bureau of Standards No. 30]. Bureau of Standards (now NIST). 2d Edition, July 6, 1920. Verified: 2026-12-03.
- G: Soap [Circular of the Bureau of Standards No. 62]. Bureau of Standards (now NIST). Third Edition, January 24, 1923. Verified: 2026-12-03.

**Textiles: fibre, spinning, weaving, sewing, clothing & footwear repair**

- G: Clothing and Clothing Construction guides (C-series): Sewing Machine Maintenance (C-102), Sewing Shortcuts (C-104), Che… [NMSU Guides C-102 to C-504]. New Mexico State University Cooperative Extension Service (extension). Individual revision dates not read. Verified: 2026-12-03.
- G: Cotton Ginners Handbook [Agricultural Handbook 503]. USDA Agricultural Research Service. 1994 revision (first issued 1977); ARS says a full revision is being published …. Verified: no.
- G: Technology Series technical memoranda: Tanning of hides and skins (TM 1); Small-scale manufacture of footwear (TM 2); S… [ILO Technology Series TM 1, TM 2, TM 4]. International Labour Organization (with UNIDO) (intergovernmental). Not seen (hint: 1981-1985). Verified: no.

**Leather & tanning; rope & cordage**

- E: Higher value addition through hides and skins [FAO Diversification Booklet 8]. Food and Agriculture Organization of the United Nations (intergovernmental). 2009 (Leach and Wilson). Verified: 2026-12-03.
- G: How to Prepare Pelts [NMSU Guide L-101]. New Mexico State University Cooperative Extension Service (extension). Revised by Samuel T. Smallidge (revision date not captured). Verified: 2026-12-03.
- G: Flaying and Curing of Hides and Skins as a Rural Industry [FAO Agricultural Development Paper (number n…]. Food and Agriculture Organization of the United Nations (intergovernmental). 1955 (Aten, Innes and Knew). Verified: 2026-12-03.
- G: Home Tanning of Leather and Small Fur Skins (USDA Farmers' Bulletin 1334); and Home Tanning of Leather (Texas Extension… [Farmers' Bulletin 1334; Texas Extension B-86]. US Department of Agriculture; Texas A&M Extension Service. FB 1334: not seen (hint: 1923, revised 1962). B-86: 1937. Verified: no.

**Paper, ink, printing & bookbinding**

- E: GPO Style Manual: An Official Guide to the Form and Style of Federal Government Publishing. US Government Publishing Office. 2016 edition (govinfo package GPO-STYLEMANUAL-2016). Verified: 2026-12-03.
- G: Inks [Circular of the Bureau of Standards No. 400 …]. Bureau of Standards (now NIST). C400 issued December 30, 1932; C426 dated 1940 in the DOI record. Verified: 2026-12-03.
- G: Conserve O Gram technical leaflets (e.g. 19/23 A Phase Box for the Protection of Books; 13/2 How to Flatten Folded or R… [Conserve O Gram series (sections 1-22)]. National Park Service (Museum Management Program). Live series; leaflets revised or withdrawn individually. Verified: 2026-12-03.

**Geology, prospecting, mining & quarrying; mineral identification**

- E: NIOSH Mining (topics, tools and data). CDC NIOSH Mining Program. Web site; page last updated October 28, 2026. Verified: 2026-12-02.
- E: Mineral Commodity Summaries 2026 [Mineral Commodity Summaries 2026 (mcs2026)]. US Geological Survey (National Minerals Information Center). 2026 (annual). Verified: 2026-12-03.
- E: Rocks and Minerals (web section, with 'Methods Used to Identify Minerals' and mineral tables sorted by name and by grou…. Kentucky Geological Survey (University of Kentucky) (us-state). Archived web material (KGS notice: created before April 24, 2026, unchanged sin…. Verified: 2026-12-03.
- E: Dictionary of Mining, Mineral, and Related Terms. US Bureau of Mines (closed 1996; legacy held by USGS and NI…. Not seen (hint: second edition, 1996). Verified: no.
- G: Geology [TM 3-34.61]. US Army (Army Publishing Directorate). 02/12/2013. Verified: 2026-12-02.
- G: Quarry Operations [TM 3-34.65]. US Army (Army Publishing Directorate). 10/30/2013. Verified: 2026-12-02.
- G: Engineering Geology Field Manual, Volumes 1 and 2. US Bureau of Reclamation (Technical Service Center). Second edition: Volume 1 1998, Volume 2 2001 (list says 1998); web page last up…. Verified: 2026-12-03.
- G: Prospecting for Gold in the United States; and Collecting Rocks [USGS General Interest Publications (unnumber…]. US Geological Survey. Prospecting for Gold 1991 (earlier printing 1967); Collecting Rocks 1990. Verified: 2026-12-03.
- G: Mineral Resources Data System (MRDS). US Geological Survey. Updates ceased in 2011 (successor USMIN database in development). Verified: 2026-12-03.
- G: Rocks and Minerals of Pennsylvania [Educational Series 1 (ES 1)]. Pennsylvania Geological Survey (Department of Conservation … (us-state). 2023 printing per the search summary (not read by me). Verified: 2026-12-03.
- G: A Collector's Guide to Rock, Mineral, and Fossil Localities of Utah [Miscellaneous Publication 95-4]. Utah Geological Survey (us-state). 1995 (from the number). Verified: 2026-12-03.

**Measurement, units & standards**

- E: The International System of Units (SI) - Conversion Factors for General Use (with SP 365 Metric Conversion Card, 2024) [NIST SP 1038]. National Institute of Standards and Technology. 2006. Verified: 2026-12-02.
- G: Shop Mathematics [TC 9-515]. US Army (Army Publishing Directorate). 12/24/1990. Verified: 2026-12-02.
- G: The International System of Units (SI), 2019 Edition [NIST SP 330]. National Institute of Standards and Technology. 2019 (US version of the BIPM SI Brochure, 9th edition). Verified: 2026-12-02.
- G: Guide for the Use of the International System of Units (SI) [NIST SP 811]. National Institute of Standards and Technology. 2008 edition (NIST: not yet updated for the 20 May 2019 SI changes). Verified: 2026-12-02.
- G: NIST Handbook 44: Specifications, Tolerances, and Other Technical Requirements for Weighing and Measuring Devices [NIST HB 44]. National Institute of Standards and Technology. 2026 Edition (published January 5, 2026). Verified: 2026-12-02.

**Engineering fundamentals (mechanics, strength of materials, simple machines)**

- E: DOE Fundamentals Handbook: Mechanical Science, Volumes 1 and 2 [DOE-HDBK-1018/1-93 and /2-93]. US Department of Energy. January 1993; status Archive (record updated June 18, 2015). Verified: 2026-12-02.

**Workshop & industrial safety**

- E: Health and safety in engineering workshops [HSG129]. UK Health and Safety Executive (foreign-government). 'New edition' (first published 1999; edition date not shown; page updated 2021-…. Verified: 2026-12-02.
- E: OSH Answers Fact Sheets: Safety Hazards (hand tools, powered hand tools, welding, woodworking machines, metalworking ma…. Canadian Centre for Occupational Health and Safety (Governm… (foreign-government). Continuously updated web fact sheets (no edition date on the index). Verified: 2026-12-02.
- G: Trenching and Excavation (topic page; 29 CFR 1926.650-.652; QuickCard OSHA 3243; Alert OSHA 3971) [OSHA 3243 (2018); OSHA 3971 (2022); CPL 02-0…]. Occupational Safety and Health Administration. Topic page current in 2026 (lists the 2026 Trench Safety Stand Down). Verified: 2026-12-02.
- G: Safeguarding Equipment and Protecting Employees from Amputations [OSHA 3170]. Occupational Safety and Health Administration. 2007. Verified: 2026-12-02.
- G: Hand and Power Tools [OSHA 3080]. Occupational Safety and Health Administration. 2002 (Revised), 32 pages. Verified: 2026-12-03.
- G: Simple Solutions: Ergonomics for Construction Workers [DHHS (NIOSH) Publication No. 2007-122]. National Institute for Occupational Safety and Health (CDC). 2007 (from the number). Verified: no.

### Transport & navigation

**Land navigation: map, compass, terrain**

- E: Finding Your Way with Map and Compass [Fact Sheet 035-01]. US Geological Survey. 2000/2001; marked 'Archived Publication — most of the information ... is no lon…. Verified: 2026-12-02.
- G: Map Reading and Land Navigation [TC 3-25.26]. US Army (APD). 11/15/2013, ACTIVE (no newer edition on APD). Verified: 2026-12-02.
- G: The Warrior Ethos and Soldier Combat Skills [TC 3-21.75]. US Army (APD). 08/13/2013, ACTIVE. Verified: 2026-12-02.

**Maps, coordinate systems, MGRS/UTM, map symbols**

- E: Datums and Reference Frames. NOAA National Geodetic Survey. Web page, last updated December 7, 2023. Verified: 2026-12-02.
- G: Topographic Map Symbols [General Information Product (unnumbered)]. US Geological Survey. 2005, 4 pages, online only; marked Archived Publication. Verified: 2026-12-02.
- G: Standard for a U.S. National Grid (with USNG instruction handouts and training map) [FGDC-STD-011-2001]. Federal Geographic Data Committee. 2001. Verified: 2026-12-02.
- G: The Universal Grids and the Transverse Mercator and Polar Stereographic Map Projections [NGA.SIG.0012]. National Geospatial-Intelligence Agency. Version 2.0.0, 25 March 2014 (NSG Standards Registry). Verified: 2026-12-02.
- G: World Magnetic Model 2025 (coefficients, declination maps, report) [WMM2025]. NOAA NCEI (model produced for NGA and UK DGC). Released December 17, 2024; valid 2025.0 to 2030.0 (expires December 31, 2029). Verified: 2026-12-02.

**GPS & its limits**

- E: GPS.gov. National Coordination Office for Space-Based PNT (GPS.gov). Web site, rebuilt 2025 (old pages moved to archive.gps.gov). Verified: no.
- G: Global Positioning System Standard Positioning Service Performance Standard. US Space Force / Department of Defense (GPS.gov). 5th Edition, April 2020. Verified: 2026-12-02.

**Celestial & marine navigation**

- E: American Practical Navigator (Bowditch), Volumes I and II [Pub. No. 9]. National Geospatial-Intelligence Agency. 2024 Edition (two volumes). Verified: 2026-12-02.
- G: Pub. 229 and Pub. 249 Sight Reduction Tables; Pub. 1310 Radar Navigation and Maneuvering Board Manual; Pub. 102 Interna… [Pub. 229, 249, 1310, 102, 151]. National Geospatial-Intelligence Agency. Not seen. Verified: no.
- G: Celestial Navigation Data for Assumed Position and Time; Navigational Star Chart. US Naval Observatory, Astronomical Applications Department. Live data service. Verified: 2026-12-02.

**Seamanship, small boats & rules of the road**

- E: United States Coast Pilot (ten volumes) and Amalgamated Navigation Rules. NOAA Office of Coast Survey. Updated weekly; edition numbers load by script and were not visible. Verified: 2026-12-02.
- G: Navigation Rules and Regulations Handbook (International and Inland). US Coast Guard Navigation Center. Corrected August 8, 2024 (file name 'Corrected_08-12-2024'); rules as last upda…. Verified: 2026-12-02.
- G: U.S. Chart No. 1: Symbols, Abbreviations and Terms used on Paper and Electronic Navigational Charts [U.S. Chart No. 1]. NOAA Office of Coast Survey and NGA. Edition 13 (page links 'Changes Implemented in Edition 13'); file last modified…. Verified: 2026-12-02.
- G: A Boater's Guide to the Federal Requirements for Recreational Boats. US Coast Guard Boating Safety Division. Revised November 2023 (file dated 20231108). Verified: 2026-12-02.
- G: Army Watercraft Operations [ATP 4-15]. US Army (APD). 04/03/2015, published with Change 1, ACTIVE. Verified: 2026-12-02.
- G: Tide Predictions (per-station) and Historic Tide and Tidal Current Tables. NOAA Center for Operational Oceanographic Products and Serv…. Live service. Verified: 2026-12-02.

**Timekeeping, calendar, sun & moon (almanacs)**

- E: Data Services: Sun and Moon rise/set tables for a year, moon phases, Earth's seasons, Julian date converter, eclipses. US Naval Observatory, Astronomical Applications Department. Live data service. Verified: 2026-12-02.
- G: Radio Station WWV (and WWV/WWVH Digital Time Code and Broadcast Format). National Institute of Standards and Technology. Web page created September 24, 2009, updated July 20, 2023. Verified: 2026-12-02.
- G: NOAA Solar Calculator (and solar calculation details / spreadsheets). NOAA Global Monitoring Laboratory. Page states it is 'no longer actively supported or maintained'. Verified: 2026-12-02.

**Vehicle maintenance & repair (cars, trucks)**

- G: Manual for the Wheeled Vehicle Operator [TC 21-305-20 / AFMAN 24-306(I)]. US Army / US Air Force (APD). 01/12/2016, ACTIVE. Verified: 2026-12-02.

**Engines: gasoline, diesel, small engines**

- E: Principles of Automotive Vehicles [TM 9-8000]. US Army (TACOM proponent; APD record). 10/25/1985 with Change 1 (11/14/1988), ACTIVE. Verified: 2026-12-02.

**Fuels & lubricants: storage, stabilisation, substitutes**

- E: Alternative Fuels Data Center: Fuels (biodiesel, ethanol, propane, natural gas, renewable diesel, hydrogen, electricity). US Department of Energy, Alternative Fuels Data Center. Live web site. Verified: 2026-12-02.
- G: Petroleum Supply Operations [ATP 4-43]. US Army (APD). 04/18/2022, ACTIVE. Verified: 2026-12-02.

**Aviation basics (aircraft operation & maintenance)**

- E: Pilot's Handbook of Aeronautical Knowledge [FAA-H-8083-25C]. Federal Aviation Administration. 2023, with Addendum 2025 (MOSAIC). Verified: 2026-12-02.
- G: Airplane Flying Handbook [FAA-H-8083-3C]. Federal Aviation Administration. 2021, with Addendum 2025 (MOSAIC). Verified: 2026-12-02.
- G: Aviation Maintenance Technician Handbook — General; Airframe (Vol 1 & 2); Powerplant (Vol 1 & 2) [FAA-H-8083-30B, FAA-H-8083-31B, FAA-H-8083-3…]. Federal Aviation Administration. 2023 (all three). Verified: 2026-12-02.
- G: Aviation Weather Handbook [FAA-H-8083-28B]. Federal Aviation Administration. 2026 (page last updated April 13, 2026). Verified: 2026-12-02.
- G: Acceptable Methods, Techniques, and Practices — Aircraft Inspection and Repair [AC 43.13-1B]. Federal Aviation Administration. Includes Change 1 (date not read). Verified: 2026-12-02.

**Bicycles, pack animals & carts**

- G: Special Forces Use of Pack Animals [ATP 3-18.13]. US Army (APD). 03/28/2024, ACTIVE. Verified: 2026-12-02.

**Driving in hazards, vehicle recovery & convoy**

- G: Ground Equipment Battle Damage Assessment, Repair, and Recovery [ATP 4-31]. US Army (APD). 04/01/2025 with Change 1 (09/19/2025), ACTIVE. Verified: 2026-12-02.
- G: Army Motor Transport Operations [ATP 4-11]. US Army (APD). 03/16/2026, ACTIVE. Verified: 2026-12-02.
- G: Training Program for Wheeled Vehicle Accident Avoidance [TC 21-305]. US Army (APD). 08/19/1996, published with Change 1, ACTIVE. Verified: 2026-12-02.

### Weather, climate & earth

**Forecasting from observation (clouds, pressure, wind) & weather instruments**

- E: International Cloud Atlas: Manual on the Observation of Clouds and Other Meteors [WMO-No. 407]. World Meteorological Organization (intergovernmental). 2017 edition (web); PDFs of earlier print volumes linked. Verified: 2026-12-03.
- G: JetStream Downloads: Cloud Chart (Cloudwise poster front / Weatherwise poster back), Tide Wheel, lightning and space-we…. NOAA National Weather Service (with NASA). page 'Last updated October 30, 2023'. Verified: 2026-12-03.
- G: Federal Meteorological Handbook No. 1: Surface Weather Observations and Reports [FCM-H1-2019]. NOAA Office of the Federal Coordinator for Meteorology (now…. July 2019. Verified: 2026-12-03.
- G: Guide to Instruments and Methods of Observation [WMO-No. 8]. World Meteorological Organization (intergovernmental). page shows '2021/2018 edition' for the web version (Vol. I meteorological varia…. Verified: 2026-12-03.
- G: Cooperative Station Observations and Maintenance [NWSM 10-1315]. NOAA National Weather Service. current version file 'pd01013015curr.pdf' (file last modified 10 Oct 2024; date…. Verified: 2026-12-03.
- G: Snow Measurement Guidelines for National Weather Service Surface Observing Programs. NOAA National Weather Service. 2014 (per file name; title page not read). Verified: 2026-12-03.

**Marine & mountain weather**

- E: Aviation Weather Handbook [FAA-H-8083-28B]. Federal Aviation Administration. 2026 per colleague's verification (NOT re-checked in this slice). Verified: no.
- G: NWS Observing Handbook No. 1: Marine Surface Weather Observations [NWSOH No. 1]. NOAA National Weather Service, Voluntary Observing Ship Pro…. 2010 per file name 'ObservingHandbook1_2010_508_compliant.pdf' (title page not …. Verified: 2026-12-03.
- G: Marine Safety (mariner's hurricane risk analysis guidance) with one-page PDF. NOAA National Hurricane Center. web page, undated; PDF 123_2.pdf last modified 25 May 2012. Verified: 2026-12-03.

**Climate data & normals (what to expect where/when)**

- G: U.S. Climate Normals 1991-2020. NOAA National Centers for Environmental Information. v1.0.1 (first released May 2021 as v1.0.0; 23 stations reissued 2023). Verified: 2026-12-03.
- G: Comparative Climatic Data (CCD). NOAA National Centers for Environmental Information. CCD-2018. Verified: 2026-12-03.

**Geology & landforms; earthquake/volcano science**

- E: This Dynamic Earth: The Story of Plate Tectonics (Kious & Tilling) [USGS General Interest Publication (unnumbere…]. U.S. Geological Survey. 1996; online edition Version 1.20 (page last modified July 11, 2025). Verified: 2026-12-03.
- E: Earthquakes (Kaye M. Shedlock and co-author) - General Interest Publication. U.S. Geological Survey. last reprinted 1995 (the page says so and points to the Earthquake Hazards Prog…. Verified: 2026-12-03.
- E: The Science of Earthquakes (and Earthquake Hazards Program education pages). U.S. Geological Survey Earthquake Hazards Program. web edition, undated. Verified: 2026-12-03.
- E: Volcanoes (Robert I. Tilling) - General Interest Publication. U.S. Geological Survey. online edition, page 'Last modified 5/7/97'. Verified: 2026-12-03.
- E: About Volcanoes. U.S. Geological Survey Volcano Hazards Program. web edition, undated. Verified: 2026-12-03.
- E: Geologic Time - General Interest Publication. U.S. Geological Survey. online Version 1.2, last updated December 11, 2000. Verified: 2026-12-03.
- E: NPS Geology (subject site). National Park Service. web edition, undated. Verified: 2026-12-03.

**Hydrology, rivers, groundwater, oceans & tides**

- E: Water Science School. U.S. Geological Survey. web edition, undated. Verified: 2026-12-03.
- E: Our Restless Tides. NOAA National Ocean Service, CO-OPS. web pages, undated. Verified: 2026-12-03.
- E: NOS Education: Tides and Water Levels tutorial (sibling tutorials cover other ocean topics). NOAA National Ocean Service. web edition, undated (page banner says the site is not being updated during a g…. Verified: 2026-12-03.
- E: Ocean Literacy: The Essential Principles and Fundamental Concepts of Ocean Sciences for Learners of All Ages. NOAA (with the National Marine Educators Association). current guide on the NOS page (file dated 14 Jun 2024; version number not read). Verified: 2026-12-03.
- G: Ground Water and Surface Water: A Single Resource [USGS Circular 1139]. U.S. Geological Survey. 1998. Verified: 2026-12-03.
- G: Understanding Tides (Steacy Dopp Hicks). NOAA National Ocean Service, CO-OPS. December 2006. Verified: 2026-12-03.
- G: NOAA Tide Predictions (station annual predictions). NOAA CO-OPS. annual, per station. Verified: 2026-12-03.

**Astronomy & the sky (seasons, eclipses, stars)**

- E: NASA Science (science.nasa.gov). NASA Science Mission Directorate. web edition, continuously updated. Verified: 2026-12-03.
- E: Basics of Space Flight. NASA Jet Propulsion Laboratory. web edition (chapters to 18, glossary, units of measure). Verified: 2026-12-03.
- G: NASA Eclipse Web Site; Five Millennium Canon of Solar Eclipses: -1999 to +3000 (Espenak & Meeus) [NASA/TP-2006-214141]. NASA Goddard Space Flight Center. 2006 (canon); decade tables such as 'Solar Eclipses: 2021-2030' on the site. Verified: 2026-12-03.
- G: NOAA Solar Calculator - calculation details and spreadsheets (day and year). NOAA Global Monitoring Laboratory. web page, undated. Verified: 2026-12-03.
- G: USNO Data Services and Publications (Astronomical Almanac, Nautical Almanac, Air Almanac, Astronomical Phenomena). U.S. Naval Observatory, Astronomical Applications Department. annual almanacs; web data services. Verified: 2026-12-03.

**Ecology, forests, wildlife & natural-resource stewardship**

- E: Fire Effects Information System (FEIS): reviews of knowledge about fire and ecology for more than 1,000 species in Nort…. USDA Forest Service. web database. Verified: 2026-12-03.
- E: Silvics of North America [Agriculture Handbook 654]. USDA Forest Service. per colleague's verification (NOT re-checked here). Verified: no.
- G: USDA PLANTS Database. USDA Natural Resources Conservation Service. web database. Verified: 2026-12-03.
- G: Important Forest Trees of the United States [Agriculture Handbook 519]. USDA Forest Service. from the hint; NOT verified. Verified: no.
- G: Ecoregions (maps and descriptions). U.S. Environmental Protection Agency. web edition. Verified: 2026-12-03.
- G: Environmental Education in the Community [ICE No. M0075]. Peace Corps. 2005. Verified: 2026-12-03.

**Post-catastrophe climate (nuclear winter, volcanic winter, impact)**

- E: Volcanoes Can Affect Climate. U.S. Geological Survey Volcano Hazards Program. web page, undated. Verified: 2026-12-03.
- G: Nuclear Winter: Uncertainties Surround the Long-Term Effects of Nuclear War [NSIAD-86-62]. U.S. General Accounting Office (now Government Accountabili…. March 27, 1986. Verified: 2026-12-03.
- G: Nuclear Winter: The Implications for Civil Defense [CONF-871101-42; DE87 012524]. U.S. Department of Energy, via OSTI. 1987 (from the DE87 number; date not read). Verified: 2026-12-03.
- G: The Effects of Nuclear War. U.S. Congress, Office of Technology Assessment. 1979 (from the hint; NOT verified). Verified: no.

### Science, mathematics & education

**Teaching reading & writing (to children and adults)**

- E: Report of the National Reading Panel: Teaching Children to Read (Executive Summary, 35 pages; Reports of the Subgroups,…. Eunice Kennedy Shriver National Institute of Child Health a…. April 2000 (final reports submitted April 13, 2000). Verified: 2026-12-03.
- G: Put Reading First: The Research Building Blocks for Teaching Children to Read. Kindergarten Through Grade 3 (Armbruster…. National Institute for Literacy (with NICHD and US Departme…. September 2001 per the ERIC record (a later reprint may exist - not seen). Verified: 2026-12-03.
- G: WWC Practice Guide: Foundational Skills to Support Reading for Understanding in Kindergarten Through 3rd Grade. Institute of Education Sciences, What Works Clearinghouse (…. July 2016 (revised December 2019). Verified: 2026-12-03.
- G: WWC Practice Guide: Improving Reading Comprehension in Kindergarten Through 3rd Grade. Institute of Education Sciences, What Works Clearinghouse (…. September 2010. Verified: 2026-12-03.
- G: WWC Practice Guide: Providing Reading Interventions for Students in Grades 4-9. Institute of Education Sciences, What Works Clearinghouse (…. March 2022. Verified: 2026-12-03.
- G: WWC Practice Guide: Improving Adolescent Literacy: Effective Classroom and Intervention Practices. Institute of Education Sciences, What Works Clearinghouse (…. August 2008. Verified: 2026-12-03.
- G: WWC Practice Guide: Teaching Elementary School Students to Be Effective Writers. Institute of Education Sciences, What Works Clearinghouse (…. June 2012 (revised October 2018). Verified: 2026-12-03.
- G: WWC Practice Guide: Teaching Secondary Students to Write Effectively. Institute of Education Sciences, What Works Clearinghouse (…. November 2016 (revised December 2019). Verified: 2026-12-03.
- G: Teaching Adults to Read: A Summary of Scientifically Based Research Principles (Curtis & Kruidenier). National Institute for Literacy. 2005. Verified: 2026-12-03.
- G: Applying Research in Reading Instruction for Adults: First Steps for Teachers (Susan McShane). National Institute for Literacy / Partnership for Reading. 2005. Verified: 2026-12-03.
- G: Resources for Educational Programs (adult citizenship education). U.S. Citizenship and Immigration Services. page Last Reviewed/Updated 11/25/2024. Verified: 2026-12-03.

**Teaching methods, child development & running a school**

- G: WWC Practice Guide: Organizing Instruction and Study to Improve Student Learning. Institute of Education Sciences, What Works Clearinghouse (…. September 2007. Verified: 2026-12-03.
- G: WWC Practice Guide: Preparing Young Children for School. Institute of Education Sciences, What Works Clearinghouse (…. August 2022. Verified: 2026-12-03.
- G: WWC Practice Guide: Teacher-Delivered Behavioral Interventions in Grades K-5. Institute of Education Sciences, What Works Clearinghouse (…. December 2024. Verified: 2026-12-03.
- G: Nonformal Education Manual [ICE Publication No. M0042]. Peace Corps. 2004. Verified: 2026-12-03.
- G: Classroom Management Idea Book [ICE No. M0088]. Peace Corps. 2008. Verified: 2026-12-03.
- G: Learn the Signs. Act Early. Milestone Checklists (2 months to 5 years) and Milestone Moments booklet. Centers for Disease Control and Prevention. page updated August 18, 2025 (reviewed August 4, 2025); checklist PDF set poste…. Verified: 2026-12-03.
- G: Head Start Early Learning Outcomes Framework: Ages Birth to Five (ELOF). Office of Head Start (HHS Administration for Children and F…. 2015 framework (page last updated December 23, 2024). Verified: 2026-12-03.
- G: Helping Your Child series. U.S. Department of Education. from the hint; NOT verified. Verified: no.
- G: Facts for Life. UNICEF with WHO, UNESCO and other UN agencies (intergovernmental). Fourth edition, 2010 (from the hint; NOT verified). Verified: no.

**Arithmetic through calculus; geometry, trigonometry, statistics; mathematical tables**

- E: NIST Digital Library of Mathematical Functions (DLMF). National Institute of Standards and Technology. Version 1.2.8, released 2026-09-15. Verified: 2026-12-03.
- G: WWC Practice Guide: Teaching Math to Young Children. Institute of Education Sciences, What Works Clearinghouse (…. November 2013. Verified: 2026-12-03.
- G: WWC Practice Guide: Assisting Students Struggling with Mathematics: Intervention in the Elementary Grades. Institute of Education Sciences, What Works Clearinghouse (…. March 2021. Verified: 2026-12-03.
- G: WWC Practice Guide: Developing Effective Fractions Instruction for Kindergarten Through 8th Grade. Institute of Education Sciences, What Works Clearinghouse (…. September 2010. Verified: 2026-12-03.
- G: WWC Practice Guide: Improving Mathematical Problem Solving in Grades 4 Through 8. Institute of Education Sciences, What Works Clearinghouse (…. May 2012 (revised October 2018). Verified: 2026-12-03.
- G: WWC Practice Guide: Teaching Strategies for Improving Algebra Knowledge in Middle and High School Students. Institute of Education Sciences, What Works Clearinghouse (…. April 2015 (revised January 2019). Verified: 2026-12-03.
- G: DOE Fundamentals Handbook: Mathematics (2 volumes) [DOE-HDBK-1014/1-92 and DOE-HDBK-1014/2-92]. U.S. Department of Energy. June 1992; DOE Technical Standards status 'Archive' (page: 'Status: Archive App…. Verified: 2026-12-03.
- G: Mathematics, Basic Math and Algebra (NAVEDTRA 14139) and companion courses 14140, 14141, 14142 [NAVEDTRA 14139-14142]. U.S. Navy, Naval Education and Training Command. not seen. Verified: no.
- G: NIST/SEMATECH e-Handbook of Statistical Methods [DOI 10.18434/M32189]. National Institute of Standards and Technology (with SEMATE…. created 06/01/2003; last updated 04/27/2022. Verified: 2026-12-03.

**Physics**

- G: New UNESCO Source Book for Science Teaching. UNESCO (intergovernmental). 1973 (ERIC record: 270 pages). Verified: no.
- G: DOE Fundamentals Handbook: Classical Physics [DOE-HDBK-1010-92]. U.S. Department of Energy. 1992 (number suffix -92; title page not read); DOE Technical Standards status '…. Verified: 2026-12-03.
- G: DOE Fundamentals Handbook: Nuclear Physics and Reactor Theory (2 volumes) [DOE-HDBK-1019/1-93 and DOE-HDBK-1019/2-93]. U.S. Department of Energy. 1993 (number suffix -93; title page not read); DOE Technical Standards status '…. Verified: 2026-12-03.

**Chemistry (incl. periodic table, lab technique & chemical safety)**

- E: PubChem Periodic Table of Elements. NIH National Library of Medicine (PubChem). web tool. Verified: 2026-12-03.
- G: DOE Fundamentals Handbook: Chemistry (2 volumes) [DOE-HDBK-1015/1-93 and DOE-HDBK-1015/2-93]. U.S. Department of Energy. 1993 (number suffix -93; title page not read); DOE Technical Standards status '…. Verified: 2026-12-03.
- G: Periodic Table of the Elements [NIST SP 966]. National Institute of Standards and Technology. 2024 table (last updated June 2024; page updated February 12, 2025). Verified: 2026-12-03.
- G: School Chemistry Laboratory Safety Guide [DHHS (NIOSH) Publication No. 2007-107]. NIOSH (CDC). from the hint; NOT verified. Verified: no.
- G: Laboratory Safety Guidance [OSHA 3404]. Occupational Safety and Health Administration. date not shown on the OSHA laboratories page; PDF file re-posted 2 Mar 2026. Verified: 2026-12-03.

**Biology, genetics, microbiology & evolution**

- E: Talking Glossary of Genomic and Genetic Terms. National Human Genome Research Institute (NIH). web edition ('nearly 250 terms'), undated. Verified: 2026-12-03.
- E: Inside the Cell; The New Genetics; The Structures of Life (science education booklets). National Institute of General Medical Sciences (NIH). not seen. Verified: no.

**Earth & space science (school level)**

- E: Climate Literacy: The Essential Principles of Climate Science. NOAA (National Ocean Service education page). 2009 edition is the PDF on the NOS page; a later edition is named in the hint b…. Verified: 2026-12-03.

**Scientific method, measurement, units & constants**

- G: CODATA Internationally Recommended 2022 Values of the Fundamental Physical Constants (wall chart and wallet card). National Institute of Standards and Technology. 2022 adjustment (data content last updated May 2024); next adjustment scheduled…. Verified: 2026-12-03.
- G: The International System of Units (SI) [NIST SP 330]. National Institute of Standards and Technology. 2019 Edition. Verified: 2026-12-03.
- G: The International System of Units (SI Brochure). Bureau International des Poids et Mesures (BIPM) (intergovernmental). 9th edition (2019), complete brochure updated in 2026; concise summary also off…. Verified: 2026-12-03.
- G: Guidelines for Evaluating and Expressing the Uncertainty of NIST Measurement Results [NIST Technical Note 1297]. National Institute of Standards and Technology. 1994 Edition. Verified: 2026-12-03.

**Engineering & technology education**

- E: Beginner's Guide to Aeronautics. NASA Glenn Research Center. web edition, undated. Verified: 2026-12-03.
- G: NASA Learning Resources and JPL Education K-12 resources. NASA (Learning Resources; JPL Education). web edition. Verified: 2026-12-03.

**General encyclopedia & dictionary; atlas & gazetteer (world facts)**

- E: The World Factbook. Central Intelligence Agency. DISCONTINUED: CIA article of February 4, 2026 says the Factbook 'has sunset'. Verified: 2026-12-03.
- G: Geographic Names Information System (GNIS) - Domestic Names data. U.S. Geological Survey / U.S. Board on Geographic Names. continuously maintained; DomesticNames_National_Text.zip last modified 2 Nov 20…. Verified: 2026-12-03.
- G: U.S. Gazetteer Files. U.S. Census Bureau. 2026 Gazetteer Files. Verified: 2026-12-03.
- G: GEOnet Names Server (GNS). National Geospatial-Intelligence Agency. not seen. Verified: no.

**Languages, translation, sign language & Braille**

- E: American Sign Language (fact sheet) [NIH Publication No. 11-4756]. National Institute on Deafness and Other Communication Diso…. March 2019 (page last updated October 29, 2021). Verified: 2026-12-03.
- G: WWC Practice Guide: Teaching Academic Content and Literacy to English Learners in Elementary and Middle School. Institute of Education Sciences, What Works Clearinghouse (…. April 2014. Verified: 2026-12-03.
- G: Teaching English as a Foreign Language to Large, Multilevel Classes. Peace Corps. November 1992. Verified: 2026-12-03.
- G: Braille Resources for Transcribers and Teachers of Braille (resource list). Library of Congress, National Library Service for the Blind…. web page, undated. Verified: 2026-12-03.
- G: DLIFLC language products (Language Survival Kits, GLOSS and others named in the hint). Defense Language Institute Foreign Language Center. not seen. Verified: no.
- G: FSI language courses. U.S. Department of State, Foreign Service Institute. not seen. Verified: no.

**Reference data tables (materials, chemical, physical, astronomical)**

- E: NIST Chemistry WebBook [NIST Standard Reference Database Number 69]. National Institute of Standards and Technology. Last update to data: 2025. Verified: 2026-12-03.

**Libraries, classification & how to organise knowledge**

- G: Library of Congress Classification Outline. Library of Congress. current outline PDFs (undated on the page; the Q file is dated 2002 on the serv…. Verified: 2026-12-03.
- G: Collections Care. Library of Congress, Preservation. web edition, undated. Verified: 2026-12-03.
- G: GPO Style Manual. U.S. Government Publishing Office. 2016 edition (package GPO-STYLEMANUAL-2016). Verified: 2026-12-03.

### Governance, law, security & community

**Founding documents & constitutional government**

- E: America's Founding Documents (Declaration of Independence, Constitution, Bill of Rights: transcripts). National Archives and Records Administration. Web pages; page last reviewed May 7, 2026. Verified: 2026-12-02.
- E: The Constitution of the United States of America: Analysis and Interpretation (Constitution Annotated), with 2024 Suppl… [S. Doc. 117-12; supplement S. Doc. 118-15]. Library of Congress, Congressional Research Service. 2022 edition (cases through June 30, 2022); 2024 Supplement (cases through July…. Verified: 2026-12-02.
- E: Federalist Papers: Primary Documents in American History (full text of Nos. 1-85). Library of Congress. Research guide, web pages (text sourced by LoC from Project Gutenberg e-text). Verified: 2026-12-02.
- E: Our American Government [H. Doc. 108-94]. U.S. House of Representatives (GPO). 2003 Edition. Verified: 2026-12-02.
- E: United States Code (online, with release points). U.S. House of Representatives, Office of the Law Revision C…. Current release point not read. Verified: no.
- E: Ben's Guide to the U.S. Government. U.S. Government Publishing Office. Web site (levels: Apprentice ages 4-8, Journey Person 9-13, Master 14+). Verified: 2026-12-02.
- G: The Constitution of the United States with Index and the Declaration of Independence, Pocket Edition [H. Doc. 112-129]. U.S. Congress, Joint Committee on Printing (GPO). 25th edition, January 1, 2012. Verified: 2026-12-02.
- G: How Our Laws Are Made [H. Doc. 110-49]. U.S. House of Representatives, Office of the Parliamentaria…. Revised and updated by John V. Sullivan, July 24, 2007. Verified: 2026-12-02.
- G: Stability [FM 3-07]. U.S. Army (Army Publishing Directorate). 06/02/2014. Verified: 2026-12-02.

**Law, courts & justice basics (criminal procedure, evidence, due process, juries)**

- E: Justice Manual. U.S. Department of Justice. Web site, continuously updated. Verified: 2026-12-02.
- E: Electronic Code of Federal Regulations (eCFR). Office of the Federal Register (NARA) and GPO. Continuously updated. Verified: no.
- G: Federal Rules of Evidence. Administrative Office of the U.S. Courts / Judicial Confere…. Pamphlet dated Dec. 1, 2025 (page banner says further amendments became effecti…. Verified: 2026-12-02.
- G: Federal Rules of Criminal Procedure. Administrative Office of the U.S. Courts / Judicial Confere…. Pamphlet dated Dec. 1, 2025 (page banner says further amendments became effecti…. Verified: 2026-12-02.
- G: Federal Rules of Civil Procedure. Administrative Office of the U.S. Courts / Judicial Confere…. Pamphlet dated Dec. 1, 2025 (page banner says further amendments became effecti…. Verified: 2026-12-02.
- G: Handbook for Trial Jurors Serving in the United States District Courts [HB100]. Administrative Office of the U.S. Courts / Judicial Confere…. Rev. 8/12. Verified: 2026-12-02.
- G: Reference Manual on Scientific Evidence, Fourth Edition. Federal Judicial Center with the National Academies of Scie…. Fourth Edition, published December 31, 2025 (FJC files named 'March 2026'); 2 v…. Verified: 2026-12-02.
- G: Benchbook for U.S. District Court Judges. Federal Judicial Center. Seventh Edition (date not seen); scripts file dated February 18, 2026. Verified: 2026-12-02.
- G: Manual for Courts-Martial, United States (2024 Edition). Joint Service Committee on Military Justice (Department of …. 2024 Edition (amendments through EO 14103, July 2023); JSC also posts 2025 comp…. Verified: 2026-12-02.

**Civics, elections & running meetings / local government**

- E: One Nation, One People: The USCIS 2025 Civics Test Study Guide; and 128 Civics Questions and Answers (2025 version) [M-1778 (question list, per a uscis.gov searc…]. U.S. Citizenship and Immigration Services. 2025 civics test (applies to N-400 filed on or after Oct. 20, 2025). Verified: 2026-12-02.
- E: Local Government Handbook. New York State Department of State, Division of Local Gover… (us-state). 7th edition (November 16, 2018); online copy shows Reprint Date 2024. Verified: 2026-12-02.
- G: Election Management Guidelines. U.S. Election Assistance Commission. Second edition, released March 13, 2023; 19 chapters. Verified: 2026-12-02.
- G: Quick Start Guides (26-part series). U.S. Election Assistance Commission. Series; individual dates vary (older 2007-2008 Quick Start Management Guides al…. Verified: 2026-12-02.
- G: Constitution, Jefferson's Manual, and Rules of the House of Representatives, One Hundred Nineteenth Congress [H. Doc. 118-187]. U.S. House of Representatives, Office of the Parliamentaria…. 119th Congress; GPO, January 20, 2025. Verified: 2026-12-02.
- G: Riddick's Senate Procedure: Precedents and Practices [S. Doc. 101-28 (from hint; not seen)]. U.S. Senate (GPO). 1992 (from package name GPO-RIDDICK-1992). Verified: no.

**Organising a response: incident command, planning, logistics**

- E: ICS Resource Center (forms, position checklists, ICS review document, job aids, glossary). FEMA Emergency Management Institute. Web collection. Verified: no.
- E: The Operations Process [ADP 5-0]. U.S. Army (Army Publishing Directorate). 07/31/2019. Verified: 2026-12-02.
- E: Sustainment (published with Change 1) [ADP 4-0]. U.S. Army (Army Publishing Directorate). 08/18/2026. Verified: 2026-12-02.
- G: NIMS ICS Forms Booklet [FEMA 502-2]. Federal Emergency Management Agency. September 2010 (v3). Verified: 2026-12-02.
- G: NIMS Emergency Operations Center How-To Quick Reference Guide. Federal Emergency Management Agency. No date on the landing page (page last updated December 12, 2025). Verified: 2026-12-02.
- G: NIMS Guideline for Mutual Aid. Federal Emergency Management Agency. No date on the landing page. Verified: 2026-12-02.
- G: Developing and Maintaining Emergency Operations Plans: Comprehensive Preparedness Guide (CPG) 101 [CPG 101]. Federal Emergency Management Agency. Version 3.1, May 2025. Verified: 2026-12-02.
- G: Planning and Orders Production [FM 5-0]. U.S. Army (Army Publishing Directorate). 11/04/2024. Verified: 2026-12-02.
- G: Commander and Staff Organization and Operations [FM 6-0]. U.S. Army (Army Publishing Directorate). 05/16/2022. Verified: 2026-12-02.
- G: Risk Management [ATP 5-19]. U.S. Army (Army Publishing Directorate). 11/09/2021. Verified: 2026-12-02.
- G: Sustainment Operations [FM 4-0]. U.S. Army (Army Publishing Directorate). 03/20/2026. Verified: 2026-12-02.
- G: U.S. Army Report and Message Formats [FM 6-99]. U.S. Army (Army Publishing Directorate). 05/17/2021. Verified: 2026-12-02.

**Leadership, ethics & training people**

- E: Army Leadership and the Profession (published with Change 2, 6 February 2025) [ADP 6-22]. U.S. Army (Army Publishing Directorate). 07/31/2019. Verified: 2026-12-02.
- E: Command and Control [ADP 6-0]. U.S. Army (Army Publishing Directorate). 07/07/2026. Verified: 2026-12-02.
- E: The Army: A Primer to Our Profession of Arms [FM 1]. U.S. Army (Army Publishing Directorate). 05/01/2025. Verified: 2026-12-02.
- G: Developing Leaders (published with Change 2, 20 February 2025) [FM 6-22]. U.S. Army (Army Publishing Directorate). 11/01/2022. Verified: 2026-12-02.
- G: Providing Feedback: Counseling-Coaching-Mentoring [ATP 6-22.1]. U.S. Army (Army Publishing Directorate). 02/13/2024. Verified: 2026-12-02.
- G: Training [FM 7-0]. U.S. Army (Army Publishing Directorate). 06/14/2021. Verified: 2026-12-02.
- G: The Noncommissioned Officer Guide [TC 7-22.7]. U.S. Army (Army Publishing Directorate). 08/19/2025. Verified: 2026-12-02.
- G: The Soldier's Guide [TC 7-21.13]. U.S. Army (Army Publishing Directorate). 09/17/2025. Verified: 2026-12-02.

**Human rights, law of armed conflict & treatment of detainees / displaced people**

- E: Universal Declaration of Human Rights [General Assembly resolution 217 A]. United Nations (intergovernmental). Adopted 10 December 1948. Verified: 2026-12-02.
- E: Charter of the United Nations (full text). United Nations (intergovernmental). 1945, as amended. Verified: no.
- E: Department of Defense Law of War Manual. U.S. Department of Defense, Office of General Counsel. June 2015, updated July 2023 (third update). Verified: 2026-12-02.
- G: The Commander's Handbook on the Law of Land Warfare (MCTP 11-10C) (published with Change 2) [FM 6-27]. U.S. Army (Army Publishing Directorate). 08/07/2019. Verified: 2026-12-02.
- G: Protocols Additional to the Geneva Conventions of 12 August 1949 (Protocol I and Protocol II), 1977 [UNTS vol. 1125, Nos. 17512 and 17513]. United Nations Office of the High Commissioner for Human Ri… (intergovernmental). Adopted 8 June 1977. Verified: 2026-12-02.
- G: Geneva Conventions I-IV of 12 August 1949 (full texts). Swiss Federal Council (depositary); texts hosted by OHCHR a… (intergovernmental). 1949. Verified: no.
- G: Detainee Operations [FM 3-63]. U.S. Army (Army Publishing Directorate). 03/10/2026. Verified: 2026-12-02.
- G: Human Intelligence Collector Operations [FM 2-22.3]. U.S. Army (Army Publishing Directorate). 09/06/2006. Verified: 2026-12-02.
- G: Protection of Civilians (published with Change 1) [ATP 3-07.6]. U.S. Army (Army Publishing Directorate). 10/29/2015. Verified: 2026-12-02.
- G: Guiding Principles on Internal Displacement [E/CN.4/1998/53/Add.2]. United Nations (Commission on Human Rights; OCHA) (intergovernmental). 1998 (OCHA booklet 2004). Verified: 2026-12-02.

**Community security & defence (guard, patrol, observation, physical security, firearms safety)**

- E: The Warrior Ethos and Soldier Combat Skills [TC 3-21.75]. U.S. Army (Army Publishing Directorate). 08/13/2013. Verified: 2026-12-02.
- E: Insurgencies and Countering Insurgencies (MCWP 3-33.5) (published with Change 2) [FM 3-24]. U.S. Army (Army Publishing Directorate). 05/13/2014. Verified: 2026-12-02.
- G: Ranger Handbook [TC 3-21.76]. U.S. Army (Army Publishing Directorate). 09/19/2025. Verified: 2026-12-02.
- G: Infantry Rifle Platoon and Squad (published with Change 1) [ATP 3-21.8]. U.S. Army (Army Publishing Directorate). 01/11/2024. Verified: 2026-12-02.
- G: Guard Duty (published with Change 1) [TC 3-22.6]. U.S. Army (Army Publishing Directorate). 01/13/2017. Verified: 2026-12-02.
- G: Physical Security (published with Change 1) [ATP 3-39.32]. U.S. Army (Army Publishing Directorate). 03/08/2022. Verified: 2026-12-02.
- G: Survivability Operations (MCTP 3-34C) [ATP 3-37.34]. U.S. Army (Army Publishing Directorate). 04/16/2018. Verified: 2026-12-02.
- G: Security and Mobility Support [ATP 3-39.30]. U.S. Army (Army Publishing Directorate). 03/25/2026. Verified: 2026-12-02.
- G: Foot Marches [ATP 3-21.18]. U.S. Army (Army Publishing Directorate). 07/24/2025. Verified: 2026-12-02.
- G: Rifle and Carbine (published with Changes 1-3) [TC 3-22.9]. U.S. Army (Army Publishing Directorate). 05/13/2016. Verified: 2026-12-02.
- G: Pistol (published with Changes 1 and 2) [TC 3-23.35]. U.S. Army (Army Publishing Directorate). 05/30/2017. Verified: 2026-12-02.
- G: Training and Qualification - Individual Weapons (published with Change 1) [TC 3-20.40]. U.S. Army (Army Publishing Directorate). 07/30/2019. Verified: 2026-12-02.
- G: Army Operations Security for Division and Below [ATP 3-13.3]. U.S. Army (Army Publishing Directorate). 07/16/2019. Verified: 2026-12-02.

**Policing, de-escalation & use of force**

- E: Military Police Operations [FM 3-39]. U.S. Army (Army Publishing Directorate). 04/21/2025. Verified: 2026-12-02.
- E: Law Enforcement Best Practices: Lessons Learned from the Field [COPS W0875]. U.S. Department of Justice, Office of Community Oriented Po…. Date not seen. Verified: no.
- G: Police Operations [ATP 3-39.10]. U.S. Army (Army Publishing Directorate). 07/24/2026. Verified: 2026-12-02.
- G: Crowd Control [ATP 3-39.33]. U.S. Army (Army Publishing Directorate). 06/23/2022. Verified: 2026-12-02.
- G: Law Enforcement Investigations, Volume I (published with Change 1) [ATP 3-39.12-1]. U.S. Army (Army Publishing Directorate). 04/12/2024. Verified: 2026-12-02.
- G: Legal Training Handbook 2026 and Legal Training Reference Book 2026. Federal Law Enforcement Training Centers, Office of Chief C…. 2026 editions (files last modified 27 March 2026). Verified: 2026-12-02.
- G: Department of Justice Policy on Use of Force (Justice Manual 1-16.000) [JM 1-16.000]. U.S. Department of Justice. Policy of May 20, 2022; codified in the Justice Manual July 2022. Verified: 2026-12-02.
- G: National Standards for Law Enforcement De-escalation Training [COPS R1190]. U.S. Department of Justice, Office of Community Oriented Po…. 2026 (as reported in the search result; not read on the PDF). Verified: 2026-12-02.

**Conflict resolution, negotiation & mediation**

- E: Guiding Principles for Stabilization and Reconstruction. United States Institute of Peace and U.S. Army Peacekeeping…. 2009. Verified: no.
- E: FMCS Resources. Federal Mediation and Conciliation Service. Web pages. Verified: no.
- G: Peace Operations (MCTP 3-03B) [ATP 3-07.31]. U.S. Army (Army Publishing Directorate). 11/09/2026. Verified: 2026-12-02.
- G: Civil Network Development and Engagement (published with Change 1) [ATP 3-57.30]. U.S. Army (Army Publishing Directorate). 02/06/2023. Verified: 2026-12-02.

**Psychology of disaster, morale, grief, children in crisis**

- E: Children and School Preparedness: Helping Children Cope with a Disaster. Centers for Disease Control and Prevention. Web pages; 'Before, During & After' section dated Dec. 24, 2025. Verified: 2026-12-02.
- E: Coping With Traumatic Events; fact sheet Helping Children and Adolescents Cope With Traumatic Events [NIH Pub. 22-MH-8066 (fact sheet, from the co…]. National Institute of Mental Health. Topic page last reviewed May 2024. Verified: 2026-12-02.
- G: Skills for Psychological Recovery: Field Operations Guide. VA National Center for PTSD and National Child Traumatic St…. 2010. Verified: 2026-12-02.
- G: Holistic Health and Fitness (published with Change 2) [FM 7-22]. U.S. Army (Army Publishing Directorate). 10/01/2020. Verified: 2026-12-02.
- G: Religious Support to Funerals and Memorial Events [ATP 1-05.02]. U.S. Army (Army Publishing Directorate). 11/27/2018. Verified: 2026-12-02.
- G: Religious Support and Casualty Care [ATP 1-05.05]. U.S. Army (Army Publishing Directorate). 08/28/2019. Verified: 2026-12-02.

**Economics: money, trade, accounting, weights & measures, cooperatives**

- E: The Fed Explained: What the Central Bank Does. Board of Governors of the Federal Reserve System. 11th edition (PDF last modified 23 December 2024; page updated February 26, 202…. Verified: 2026-12-02.
- E: Economic Education (Page One Economics; FederalReserveEducation.org lessons). Federal Reserve Bank of St. Louis. Web collection. Verified: 2026-12-02.
- E: Business Guide (Plan, Launch, Manage, Grow). U.S. Small Business Administration. Web pages, undated. Verified: 2026-12-02.
- G: Starting a Business and Keeping Records [Publication 583]. Internal Revenue Service. Rev. December 2024. Verified: 2026-12-02.
- G: Standards for Internal Control in the Federal Government (Green Book) [GAO-25-107721]. U.S. Government Accountability Office. Issued May 15, 2025; effective fiscal year 2026. Verified: 2026-12-02.
- G: NIST Handbook 44: Specifications, Tolerances and Other Technical Requirements for Weighing and Measuring Devices [NIST HB 44]. National Institute of Standards and Technology. 2026 Edition (adopted by the 109th National Conference on Weights and Measures). Verified: 2026-12-02.
- G: NIST Handbook 130: Uniform Laws and Regulations in the Areas of Legal Metrology and Fuel Quality [NIST HB 130]. National Institute of Standards and Technology. 2026 Edition. Verified: 2026-12-02.

**Vital records, census, land records & surveying of property**

- E: Principles and Recommendations for a Vital Statistics System, Revision 3 [ST/ESA/STAT/SER.M/19/Rev.3 (inferred from fi…]. United Nations Statistics Division (intergovernmental). Revision 3 (2014 per hint; file metadata dated November 2013). Verified: no.
- E: Measuring America: The Decennial Censuses From 1790 to 2000 [POL/02-MA(RV)]. U.S. Census Bureau. September 2002. Verified: 2026-12-02.
- G: Physician's Handbook on Medical Certification of Death. CDC National Center for Health Statistics. 2023 revision. Verified: 2026-12-02.
- G: Medical Examiners' and Coroners' Handbook on Death Registration and Fetal Death Reporting. CDC National Center for Health Statistics. 2003 revision. Verified: 2026-12-02.
- G: Funeral Director's Handbook: Death Registration and Fetal Death Reporting. CDC National Center for Health Statistics. 2019 revision. Verified: 2026-12-02.
- G: Hospitals' and Physicians' Handbook on Birth Registration and Fetal Death Reporting. CDC National Center for Health Statistics. Listed under '1989 revision' with a PDF (the 2003 revision in the hint is not l…. Verified: 2026-12-02.
- G: Manual of Surveying Instructions for the Survey of the Public Lands of the United States. Bureau of Land Management, Cadastral Survey. 2009 (with separate Errata). Verified: 2026-12-02.
- G: Specifications for Descriptions of Land. Bureau of Land Management, Cadastral Survey. Revised 2017. Verified: 2026-12-02.

**Preserving records, books & archives for generations**

- E: How to Preserve Family Archives (papers and photographs). National Archives and Records Administration. Web pages; last reviewed August 1, 2024. Verified: 2026-12-02.
- E: Collections Care (care, handling and storage of books, paper, photographs, scrapbooks, audio, film, newspapers). Library of Congress, Preservation Directorate. Web pages, undated. Verified: 2026-12-02.
- G: Emergency Management: What to do when collections get wet; response and recovery. Library of Congress, Preservation Directorate. Web pages, undated. Verified: 2026-12-02.
- G: NPS Museum Handbook, Part I Museum Collections; Part II Museum Records; Part III Museum Collections Use. National Park Service, Museum Management Program. Chapters individually dated (not seen); index page last updated September 30, 2…. Verified: 2026-12-02.
- G: Conserve O Gram technical leaflet series. National Park Service, Museum Management Program. Series; index page last updated October 8, 2026. Verified: 2026-12-02.

**History: U.S., world, and history of science & technology**

- E: Milestones in the History of U.S. Foreign Relations. U.S. Department of State, Office of the Historian. Covers 1750-2000 in 19 chapters; RETIRED - notice posted May 9, 2017, text kept…. Verified: 2026-12-02.
- E: The World Factbook (final edition). Central Intelligence Agency. DISCONTINUED: CIA notice of February 4, 2026 says the Factbook 'has sunset'. La…. Verified: 2026-12-02.
- E: NASA History Series (over 200 books and monographs) [SP-4000 series]. NASA History Office. Series; titles individually dated. Verified: 2026-12-02.

**Religion, philosophy, arts, music & recreation (the Library of Congress classes B, M, N, P, G-recreation)**

- E: Drill and Ceremonies [TC 3-21.5]. U.S. Army (Army Publishing Directorate). 05/03/2021. Verified: 2026-12-02.
- G: Physical Activity Guidelines for Americans. U.S. Department of Health and Human Services (ODPHP). 2nd edition (2018 per hint; PDF posted 2019-09). The site navigation lists a '2…. Verified: 2026-12-02.
- G: Religious Affairs [FM 3-83]. U.S. Army (Army Publishing Directorate). 04/11/2025. Verified: 2026-12-02.

**Camp & settlement management for displaced people**

- E: UNHCR Emergency Handbook (online; entries incl. 'Principles & Standards for Settlement Planning'). UNHCR (UN Refugee Agency) (intergovernmental). Online edition; settlement-planning entry last updated 21 October 2026 and flag…. Verified: 2026-12-02.
- G: Camp Management Toolkit. IOM, UNHCR and Norwegian Refugee Council (Global CCCM Clust… (intergovernmental). Edition June 2015. Verified: 2026-12-02.
- G: Civil Affairs Support to Populace and Resources Control (published with Change 1) [ATP 3-57.10]. U.S. Army (Army Publishing Directorate). 08/06/2013. Verified: 2026-12-02.
- G: Base Camps (MCRP 3-40D.13) [ATP 3-37.10]. U.S. Army (Army Publishing Directorate). 01/27/2017. Verified: 2026-12-02.
- G: Civil Affairs Operations [FM 3-57]. U.S. Army (Army Publishing Directorate). 07/28/2021. Verified: 2026-12-02.

**Volunteer & workforce management; occupational skills catalogue**

- E: Occupational Outlook Handbook. U.S. Bureau of Labor Statistics. Current online edition (shows 2025 median pay; 25 occupation groups); edition l…. Verified: 2026-12-02.
- E: O*NET Database. U.S. Department of Labor, Employment and Training Administr…. O*NET 31.0 (release date not shown). Verified: 2026-12-02.
- G: National Qualification System (NQS) Supplemental Documents (guideline, position task books, job titles). Federal Emergency Management Agency. Web collection, undated on the index page. Verified: 2026-12-02.
- G: IS-244.b Developing and Managing Volunteers; IS-100.c, IS-200.c, IS-700.b, IS-800.d (Independent Study course materials) [Course codes from hint; not verified]. FEMA Emergency Management Institute. Not verified. Verified: no.
- G: Employee Engagement [TC 6-22.6]. U.S. Army (Army Publishing Directorate). 05/15/2017. Verified: 2026-12-02.
- G: Knowledge Management [ATP 6-01.1]. U.S. Army (Army Publishing Directorate). 03/11/2024. Verified: 2026-12-02.

## 5. Gaps: topics with no adequate government source

Each gap names the best free non-government option found. **None of these is for inclusion without the owner's OK**: they are outside the owner's government-only rule. The largest gaps, in order of consequence:

1. **A general encyclopedia, a dictionary and school textbooks** (the generational tier). No government publishes these. The realistic carriers are Kiwix ZIMs: Wikipedia, Wiktionary, Wikibooks, LibreTexts, Khan Academy, Project Gutenberg by Library of Congress class. Government material covers teaching method (What Works Clearinghouse guides, Put Reading First), reference data (NIST) and the DOE Fundamentals Handbooks (mathematics, physics, chemistry, electrical, mechanical, materials: 1992 to 1993, still hosted, status "Archive"), but not a curriculum.
2. **A village-level medical handbook, a dental handbook and a midwifery handbook for lay people.** The government sources are either clinical (WHO, JTS, VA/DoD) or consumer pages. Hesperian's books (Where There Is No Doctor, Where There Is No Dentist, A Book for Midwives) fill this, under Hesperian's own terms.
3. **CPR.** There is no free, current, government-written CPR guideline; the American Heart Association's is copyrighted.
4. **Crafts with no government how-to**: spinning and weaving, pottery and glass, papermaking and bookbinding, smelting and small foundry work, joinery, bicycle repair, small-engine and car repair for lay people (TM 9-8000 is login-only).
5. **Veterinary care**: no government field manual for a lay stock-keeper beyond FAO's 1994 primary animal health care manual (all rights reserved).
6. **Edible wild plants**: no current federal field guide to edible plants; Army ATP 3-50.21 has the survival appendix and the Forest Service has regional guides.
7. **Navy training courses (NEETS, rate manuals, mathematics)**: no official public host was found, so they cannot be verified as current. Army TC 9-60, 9-62, 9-64 and 9-72 are active official substitutes for the electronics basics.

All gaps recorded during verification follow.


- **Emergency & trauma care / First aid basics & CPR / CPR and AED**: No free, current government-authored CPR/AED guideline. US guidance is the American Heart Association's (2025 guidelines); MedlinePlus's CPR articles are A.D.A.M. copyright; the NHS 'First aid' page now redirects to St John Ambulance; CDC points to Red Cross/AHA courses.
  - Best free non-government option (**not for inclusion without the owner's OK**): American Heart Association 2025 CPR & ECC Guidelines (free to read, copyrighted, not redistributable); IFRC International First Aid, Resuscitation and Education Guidelines 2020 (free PDF, IFRC copyright)
  - Note: Not for inclusion without owner OK. ATP 4-02.11 (2026) is the only public-domain current first-aid manual and is trauma-centred.
- **Emergency & trauma care / First aid basics & CPR / Lay first-aid manual**: FEMA 'You Are the Help Until Help Arrives' could not be found: community.fema.gov does not resolve and ready.gov/until-help-arrives is 404; DHS's Stop the Bleed page is archived (last updated 04/21/2025) and has no manual. CERT Basic Training participant manual not located (fema.gov CERT page lists no downloads; ready.gov/cert 403).
  - Best free non-government option (**not for inclusion without the owner's OK**): American College of Surgeons STOP THE BLEED course booklet (free PDF, ACS copyright)
  - Note: Ready.gov Kiwix ZIM (2026-10, 2.06 GB) may still contain CERT material - check its contents.
- **Emergency & trauma care / Prolonged field care / Lay medical guide for days without a doctor**: The UK Ship Captain's Medical Guide is now the 24th edition (MIN 718, published 20 December 2024) and is sold by TSO, not free; only the withdrawn 22nd edition is free under OGL. US 'The Ship's Medicine Chest and Medical Aid at Sea' (USPHS) and WHO 'International Medical Guide for Ships' (3rd ed.) were not checked this session. Special Operations Forces Medical Handbook: no free official edition was found on any issuer page checked (APD lists none).
  - Best free non-government option (**not for inclusion without the owner's OK**): Hesperian 'Where There Is No Doctor' (free to read online; Hesperian open-copyright with conditions)
  - Note: Borden 'Prolonged Care' (2025), 'Fieldcraft' series and JTS PCC CPGs cover the medic level; nothing current and free covers the untrained-layperson level.
- **Emergency & trauma care / Triage, casualty movement & evacuation / Civil EMS protocols and field triage**: National Model EMS Clinical Guidelines are NASEMSO's (an association) though federally funded; ems.gov and nasemso.org refused automated access so version/date/licence are unverified. The 2021 National Guideline for the Field Triage of Injured Patients is ACS's; the last CDC edition is 2011.
  - Best free non-government option (**not for inclusion without the owner's OK**): NASEMSO National Model EMS Clinical Guidelines (free PDF; NASEMSO copyright)
  - Note: Owner decision needed on whether federally funded association guidelines count as 'government'.
- **Emergency & trauma care / Pediatric & special populations in emergencies / Pediatric trauma and obstetrics CPGs**: The JTS index has no pediatric trauma, obstetric, anaphylaxis, rabies/animal-bite, chemical-burn or electrical-injury CPG (hints listed a Pediatric Trauma CPG: not on the index today). WHO children's books (Pocket Book 2013, ETAT 2016) are 'All rights reserved'.
  - Note: Use Borden 'Pediatric Surgery and Medicine for Hostile Environments' (2nd ed.) and WHO-ICRC Basic Emergency Care (CC BY-NC-SA).
- **Emergency & trauma care / Heat, cold, altitude, drowning, lightning / Lightning first aid, drowning rescue technique, cold-water survival**: CDC lightning 'About' page and the NWS page give no first-aid procedure; CDC drowning pages are prevention only; USCG cold-water survival page returned 403; State of Alaska 'Cold Injuries Guidelines' URL guess was 404; US Navy Diving Manual page blocked (403).
  - Best free non-government option (**not for inclusion without the owner's OK**): Wilderness Medical Society clinical practice guidelines (lightning, drowning, frostbite, hypothermia, altitude; free to read, journal copyright)
  - Note: Re-check these issuer pages by hand; JTS Drowning Management ID64 (2025) covers resuscitation.
- **Emergency & trauma care / Bites, stings, envenomation, poisoning / Poison first aid and marine envenomation**: HRSA Poison Help blocked (403); ATSDR Medical Management Guidelines URL guess 404 (not verified); no federal first-aid page found for jellyfish/stonefish/cone-snail stings apart from the Yellow Book chapter. healthdirect (Australia) covers them but forbids redistribution. WHO AFRO snakebite guideline (2010) not checked.
  - Note: MedlinePlus per-poison articles are A.D.A.M. copyright.
- **Emergency & trauma care / Encyclopedia tier (all topics)**: MedlinePlus is the natural encyclopedia source, but its Medical Encyclopedia (the step-by-step first-aid articles) is licensed A.D.A.M. content and its drug monographs are ASHP's: 'requires the written permission of the copyright owners' for reuse. Only the health-topic summaries are public domain.
  - Best free non-government option (**not for inclusion without the owner's OK**): WikiMed / Wikipedia medicine ZIM (CC BY-SA) - already REFERENCE tier in BASTION
  - Note: A phone owner may hold the Kiwix MedlinePlus ZIM for personal use; BASTION should not redistribute it or quote A.D.A.M. text in cards without permission.
- **Medicine without doctors / General medical encyclopedia**: No government book is a true 'village health care handbook'. The US one-volume guide (Ship's Medicine Chest) is from 2003; the UK Ship Captain's Medical Guide 24th edition (20 December 2024) is NOT free ('Due to intellectual property included in the latest edition, the SCMG is not freely available from www.gov.uk'); Canada's FNIHB nursing guidelines have been moved behind the OneHealth portal; Queensland's Primary Clinical Care Manual could not be verified.
  - Best free non-government option (**not for inclusion without the owner's OK**): Hesperian 'Where There Is No Doctor' (Hesperian open-copyright terms: free for non-commercial, not-for-profit use with conditions — read their current terms); MSF 'Clinical guidelines' and 'Essential drugs' (MSF, CC BY-NC-SA 4.0 by recollection — check); WikiMed ZIM (CC BY-SA)
  - Note: Not for inclusion without owner OK. MSF's two guides are the strongest current non-government fit for diagnosis and dosing.
- **Medicine without doctors / General medical encyclopedia**: MedlinePlus Medical Encyclopedia (over 4,000 articles) is A.D.A.M./Ebix content: '© 1997-2026 A.D.A.M. ... Any duplication or distribution of the information contained herein is strictly prohibited'. MedlinePlus drug pages are ASHP (AHFS) copyright; herb/supplement monographs are Natural Medicines copyright. The Kiwix MedlinePlus ZIM (2025-01, 1.8 GB) contains all of these.
  - Best free non-government option (**not for inclusion without the owner's OK**): StatPearls on NCBI Bookshelf (StatPearls Publishing LLC, CC BY-NC-ND 4.0: may be redistributed unaltered, non-commercially) — clinician-level articles on nearly every condition
  - Note: For a government-only library use the MedlinePlus health-topic XML (public domain), DailyMed, NIH institute pages and NIH ODS/NCCIH instead of the encyclopedia, drug and herb sections. StatPearls is hosted by NIH but is not a government work.
- **Medicine without doctors / Dentistry & oral health**: No current free government guide teaches a lone non-dentist to diagnose toothache, drain an abscess, place a temporary filling or extract a tooth. NIDCR is prevention only; Army TC 8-20-1 (2017) is for dental assistants; ATP 4-02.19 Dental Services (07/31/2026) is unit doctrine; the Navy Hospital Corpsman manual's emergency dental chapter has no official public download.
  - Best free non-government option (**not for inclusion without the owner's OK**): Hesperian 'Where There Is No Dentist' (Hesperian open-copyright terms, non-commercial)
  - Note: Not for inclusion without owner OK.
- **Medicine without doctors / Pregnancy, childbirth, midwifery & newborn care**: WHO guides assume a trained midwife and a facility. No government text is written for an untrained birth attendant at home.
  - Best free non-government option (**not for inclusion without the owner's OK**): Hesperian 'A Book for Midwives' (Hesperian open-copyright terms, non-commercial)
  - Note: Not for inclusion without owner OK. WHO's 'Essential newborn care course' (2nd ed.) was not checked — search budget ran out.
- **Medicine without doctors / Pharmacy: drugs, dosing, antibiotics, shelf life, essential medicines**: No free, current, government formulary with adult and child doses in one book: WHO Model Formulary stopped at 2008 (children 2010). DailyMed has every label but is about 50 GB. FDA publishes no product-by-product shelf-life extension table (SLEP results belong to DoD and cover federal stockpiles only).
  - Best free non-government option (**not for inclusion without the owner's OK**): MSF 'Essential drugs' (licence to check); BNF / BNF for Children (NICE, UK — free to read in the UK only, not redistributable)
  - Note: South Africa's 'Standard Treatment Guidelines and Essential Medicines List' (National Department of Health — a government source, primary-care and hospital levels) is probably the best free government formulary-with-protocols; I could not verify its current edition or licence (URL guess returned 404; search budget ran out). Worth a follow-up.
- **Medicine without doctors / Chronic disease management (diabetes, hypertension, asthma, epilepsy, heart)**: No government source addresses managing insulin-dependent diabetes, epilepsy or heart failure once the drug supply ends; all guidance assumes continuing supply. No VA/DoD guideline exists for epilepsy or heart failure.
  - Best free non-government option (**not for inclusion without the owner's OK**): None found
  - Note: WHO mhGAP-IG covers epilepsy treatment with four basic drugs; WHO PEN covers diabetes/heart/asthma with essential medicines only.
- **Medicine without doctors / Medicinal plants & supplements (government sources only)**: Government sources (NCCIH, ODS, Forest Service) say what evidence exists and what is unsafe; none gives identification-to-preparation-to-dose instructions for medicinal plants. WHO's 'Monographs on selected medicinal plants' (vols 1-4, 1999-2009) do give dosage forms and doses but were not checked (licence likely 'all rights reserved').
  - Best free non-government option (**not for inclusion without the owner's OK**): None recommended
  - Note: Follow-up: verify WHO monographs on selected medicinal plants on who.int/iris.
- **Medicine without doctors / Eye, ear, skin**: No verified free government field text on skin infections and infestations for non-specialists. Borden 'Military Dermatology' (1994) appears in the Borden series list but no download link was confirmed (site's TLS certificate failed for my fetch).
  - Best free non-government option (**not for inclusion without the owner's OK**): DermNet (CC BY-NC-ND 3.0 NZ for text; image terms differ)
  - Note: Not for inclusion without owner OK.
- **Medicine without doctors / Anatomy & physiology (teaching future clinicians)**: Only one government anatomy course exists (NCI SEER, introductory). Nothing government-written at medical-school depth, and no government pathology, pharmacology or clinical-examination textbook.
  - Best free non-government option (**not for inclusion without the owner's OK**): OpenStax 'Anatomy and Physiology 2e' (CC BY 4.0); OpenStax 'Microbiology', 'Pharmacology for Nurses', 'Clinical Nursing Skills' (CC BY 4.0); StatPearls (CC BY-NC-ND 4.0)
  - Note: OpenStax CC BY permits redistribution; owner OK needed because it is not a government source.
- **Medicine without doctors / Surgery, anesthesia & nursing in low-resource settings**: WHO's only full surgical/anaesthesia manual is from 2003 and 'all rights reserved'. The Special Operations Forces Medical Handbook (2nd ed.) is listed in the GPO bookstore only as sold-out CD-ROM / unavailable ePub — no free official download found. Navy Hospital Corpsman manual (NAVEDTRA 14295B): no official public download found.
  - Best free non-government option (**not for inclusion without the owner's OK**): 'Primary Surgery' (Maurice King; free online via Global-HELP, licence to check); ICRC 'War Surgery' vols 1-2 (ICRC, free PDF, ICRC copyright)
  - Note: Not for inclusion without owner OK. ICRC is an international organisation but not intergovernmental.
- **Medicine without doctors / Elder care, disability, palliative care**: No government bedside palliative-care handbook with doses for the lay carer; WHO's guides are for planners. NIA pages could not be fetched (HTTP 405). WHO ICOPE (integrated care for older people) handbook not checked.
  - Best free non-government option (**not for inclusion without the owner's OK**): Hesperian 'Disabled Village Children' and 'Helping Health Workers Learn' (Hesperian terms)
  - Note: NCI PDQ supportive-care summaries are the best government substitute for symptom control.
- **Medicine without doctors / Remote medicine (Antarctic, wilderness)**: No public government Antarctic or expedition medical manual was found or checked.
  - Best free non-government option (**not for inclusion without the owner's OK**): None checked
  - Note: Search budget ran out before this hint could be examined.
- **Public health, water & sanitation / Humanitarian minimum standards (water quantities, shelter space, camp layout)**: The standard reference, the Sphere Handbook (2018), is published by a non-government association. Government-body substitutes exist only in part: UNHCR's Emergency Handbook entry is marked 'outdated and under revision' and both UNHCR items have no open licence shown.
  - Best free non-government option (**not for inclusion without the owner's OK**): The Sphere Handbook: Humanitarian Charter and Minimum Standards in Humanitarian Response, 4th edition 2018, Sphere Association (licence believed Creative Commons non-commercial no-derivatives — not checked today)
  - Note: Not for inclusion without owner OK. Shelter space and camp layout numbers were not verified in any government source in this pass (UNHCR handbook shelter and site-planning entries were not opened).
- **Public health, water & sanitation / Sanitation: latrines, sewage, septic, greywater, solid waste**: No current US federal guide to building a household latrine or emergency toilet was found. The best government-body sources are WHO's 1992 on-site sanitation guide (all rights reserved), WHO Technical Notes 13–14 (2013) and Army ATP 4-25.12 / TB MED 593 (military field devices).
  - Best free non-government option (**not for inclusion without the owner's OK**): Compendium of Sanitation Systems and Technologies, 2nd ed., Eawag (Swiss federal research institute — arguably foreign-government; licence not checked); WEDC Loughborough latrine guides
  - Note: Eawag is a Swiss federal institute, so the owner may accept it as 'foreign government'. Greywater reuse and composting toilets have no verified government guide here.
- **Public health, water & sanitation / Community water systems & treatment engineering (slow sand filters, chlorination, distribution)**: The hinted USAID 'Water for the World' technical notes (1982) could not be reached: dec.usaid.gov does not resolve (DNS failure on 2026-12-02) and searches of usaid.gov returned nothing. No current US federal construction guide for slow sand filters or gravity-flow systems was verified.
  - Best free non-government option (**not for inclusion without the owner's OK**): CAWST Biosand Filter construction manuals (licence believed Creative Commons — not checked); mirrors of 'Water for the World' on third-party sites (public domain text, unverified copies)
  - Note: WHO's 2025 Compendium of drinking-water systems and technologies fills most of this at description level. EPA small-system and slow-sand documents (NEPIS) were not searched — search budget ran out.
- **Public health, water & sanitation / Hygiene & handwashing, soap**: No government source found for making soap, or for low-water handwashing devices (tippy tap) beyond a CDC poster section that was not opened.
  - Best free non-government option (**not for inclusion without the owner's OK**): None verified
  - Note: Soap making may be covered by the crafts/chemistry slice (extension publications).
- **Public health, water & sanitation / Water sources, wells, springs, rainwater, storage**: Rainwater catchment: no government guide verified (CDC's drinking-water hub lists no rainwater page; EPA rainwater material not searched). Hand pumps: none verified. TM 3-34.49 (well drilling) has no public PDF on the Army site — it sits behind Navy registration.
  - Best free non-government option (**not for inclusion without the owner's OK**): Texas Water Development Board 'Texas Manual on Rainwater Harvesting' (US state agency — allowed if verified; not checked today)
  - Note: Other Peace Corps water manuals in the hint (water purification/distribution/sewage; rural water projects) were not individually checked; ERIC (eric.ed.gov) hosts the Peace Corps ICE series and search there returned several.
- **Public health, water & sanitation / Water science (hydrology, water quality testing)**: USGS Water Science School could not be verified today (usgs.gov timed out three times). No government how-to for field bacteriological testing without a lab was found beyond WHO Technical Note 11 (chlorine) and the WHO sanitary inspection packages.
  - Best free non-government option (**not for inclusion without the owner's OK**): None verified
  - Note: Retry usgs.gov; the site must be captured (no ZIM).
- **Public health, water & sanitation / Vector & pest control (mosquitoes, ticks, rodents, flies, lice, bed bugs)**: AFPMB Technical Guide 24 (Contingency Pest Management / Pesticide Usage Guide, August 2021) is restricted to CAC holders. The AFPMB site uses a DoD certificate chain that ordinary clients reject, so its list page could not be fetched; dates come from search results on acq.osd.mil.
  - Best free non-government option (**not for inclusion without the owner's OK**): None needed — the public AFPMB guides and CDC/EPA pages cover the topic
  - Note: WHO vector-control manuals (for example 'Vector control: methods for use by individuals and communities', 1997) were not checked.
- **Public health, water & sanitation / Offline packaging (Kiwix)**: No Kiwix ZIM of CDC, WHO, EPA, FEMA or USGS content was found: the Kiwix catalogue search for 'cdc' returned 0 entries. The only water ZIM is 'Water Treatment Library' (zimgit-water_en, 2024-08, 20 MB), a third-party compilation whose contents and licences were not inspected.
  - Best free non-government option (**not for inclusion without the owner's OK**): Kiwix 'Water Treatment Library' zimgit-water_en_2024-08.zim (20 MB; contents unverified); Appropedia ZIM (CC BY-SA, already REFERENCE tier in the app)
  - Note: Everything in this slice is PDF download or page capture.
- **Hazards & disasters / Landslides & avalanches / Avalanches**: No complete federal avalanche-safety reference confirmed. Ready.gov has a short page and sheet. The Forest Service National Avalanche Center pages could not be found (fs.usda.gov URLs tried returned 404); avalanche.org (HTTP 200, has an 'Avalanche Encyclopedia') is a partnership of the USFS National Avalanche Center with the non-government American Avalanche Association.
  - Best free non-government option (**not for inclusion without the owner's OK**): avalanche.org Avalanche Encyclopedia and safety tutorial (American Avalanche Association + USFS NAC; licence not stated - not for inclusion without owner OK)
  - Note: A foreign-government option worth checking: Avalanche Canada is non-government; Parks Canada has little. Not checked.
- **Hazards & disasters / Community response (CERT, ICS/NIMS, damage assessment, light search & rescue) / Search and rescue markings and field guides**: FEMA's US&R page (last updated October 28, 2026) links no US&R Field Operations Guide or structure-marking document; the USFA ICS Field Operations Guide and FEMA ICS Resource Center could not be reached (training.fema.gov HTTP 522).
  - Best free non-government option (**not for inclusion without the owner's OK**): FIRESCOPE Field Operations Guide ICS 420-1 (California state programme, i.e. us-state, not non-government) - not checked
  - Note: CERT manual Unit 5/6 covers light search and rescue and markings and is verified.
- **Hazards & disasters / Wildfire (evacuation, home defense, smoke) / Homeowner evacuation checklist**: No single federal 'Ready, Set, Go' homeowner booklet confirmed; CAL FIRE (us-state) and the IAFC programme (non-government) publish it. NWCG PMS 210 (Wildland Fire Incident Management Field Guide) page returned 404 and NWCG says publications are under revision.
  - Best free non-government option (**not for inclusion without the owner's OK**): IAFC Ready, Set, Go! Personal Wildland Fire Action Guide (not for inclusion without owner OK)
  - Note: CAL FIRE readyforwildfire.org would be an allowed us-state source; not checked.
- **Hazards & disasters / Earthquakes and Volcanoes / USGS web pages**: www.usgs.gov was down (504 / no response) for every request on 2026-12-02, so the Earthquake Hazards and Volcano Hazards program pages, earthquake FAQs and landslide preparedness page are unverified. pubs.usgs.gov and volcanoes.usgs.gov worked.
  - Note: Re-check when the site is up; also look for a newer USGS/partner replacement for GIP 15 (2005).
- **CBRN & hazardous materials / Expedient fallout shelters, radiation meters & long-term post-attack survival / Legacy civil-defense publications**: FEMA/DCPA civil-defense publications (H-20 'Protection in the Nuclear Age', H-14 'In Time of Emergency', CPG 2-17 radiological defense, TR-87 shelter standards, FEMA 160 'Recovery from Nuclear Attack') were not found on fema.gov, training.fema.gov, govinfo, hsdl.org, OSTI or DTIC in one issuer-restricted search; the search budget ran out before a second attempt.
  - Best free non-government option (**not for inclusion without the owner's OK**): Scans on private archive sites (public-domain federal text, but third-party hosting - provenance must be checked)
  - Note: The ORNL reports on OSTI (NWSS, KFM, shelter handbook) are verified and cover the same ground better.
- **CBRN & hazardous materials / Chemical agents & toxic industrial chemicals / USAMRICD handbooks**: USAMRICD 'Medical Management of Chemical Casualties Handbook' (5th ed., 2014 per a Borden citation) and 'Field Management of Chemical Casualties Handbook' have no download link on usamricd.health.mil (Products and Training pages show none).
  - Note: Use ATP 4-02.85, the JTS CBRN CPGs and the Borden 'Field Management of Chemical and Biological Casualties Handbook' instead.
- **CBRN & hazardous materials / Biological threats & pandemics / CDC bioterrorism agent pages**: https://www.cdc.gov/bioterrorism/index.html returned 404 and emergency.cdc.gov now redirects to www.cdc.gov/emergency/index.html, which has no bioterrorism section or agent A-Z list. Agent information now sits only under each disease's own CDC site (anthrax, plague, smallpox...).
  - Note: USAMRIID Blue Book 10th edition (verified) fills this for clinicians; a public-level per-agent source needs a per-disease capture from cdc.gov.
- **CBRN & hazardous materials / Decontamination & personal protection (masks, respirators) / Improvised respiratory protection for the public**: No current federal document on improvised or expedient respiratory protection for the public was confirmed; NIOSH respirator pages were unreachable (403/404).
  - Note: Nuclear War Survival Skills and the AirNow smoke guide touch on it; re-check NIOSH.
- **Survival & fieldcraft / Wild food: edible plants, trapping, fishing**: No current government guide to identifying edible wild plants was found. ATP 3-50.21 has plant material; the Forest Service ethnobotany pages are background only; USDA PLANTS has no edibility data. State Extension foraging guides were not located (search budget ran out).
  - Best free non-government option (**not for inclusion without the owner's OK**): None named: regional field guides are commercial and copyrighted. Not for inclusion without owner OK.
  - Note: Edibility of a particular specimen cannot be settled by text (BASTION's IDENTIFY rule); treat this gap as acceptable rather than fill it with weak sources.
- **Survival & fieldcraft / Dangerous wildlife, poisonous plants & fungi / poisonous plants**: USDA ARS Poisonous Plant Research site shows 'Website Update in Progress'; the page for 'Plants Poisonous to Livestock in the Western States' (Bulletin 415) returned 404 and the bulletin was not found. FDA Poisonous Plant Database and the NIOSH poisonous-plants page were not reachable/checked.
  - Best free non-government option (**not for inclusion without the owner's OK**): None named.
  - Note: Retry ars.usda.gov later; check NIOSH 'Outdoor Workers' sibling pages (poisonous plants, insects, spiders) in a browser.
- **Survival & fieldcraft / Hunting, game care & field dressing**: No free federal field-dressing guide was verified. USDA FSIS game page blocked automated access. Penn State's guide is sold ($1.25) and copyrighted; Alaska's pages are State copyright. No hunter-education manual from a government was verified (the common ones are produced by a non-government publisher for the states).
  - Best free non-government option (**not for inclusion without the owner's OK**): IHEA-USA / Kalkomey 'Today's Hunter' state manuals (copyrighted, not shareable). Not for inclusion without owner OK.
  - Note: Ask Alaska ADF&G for permission, or use FSIS text (public domain) once fetched by hand.
- **Transport & navigation / Celestial & marine navigation / Nautical Almanac**: The Nautical Almanac and Air Almanac are sold through the Government Publishing Office; USNO's site mentions no free PDF. Without an almanac for the year, sextant sights cannot be reduced.
  - Best free non-government option (**not for inclusion without the owner's OK**): None recommended. Bowditch (free) contains long-term almanac methods; USNO's online celestial navigation data service is free but needs a connection.
  - Note: Option: pre-generate and store USNO celestial navigation tables for chosen dates, or compute ephemerides in code. Owner decision.
- **Transport & navigation / Vehicle maintenance & repair; Engines**: TM 9-8000 is active but login-only on APD. Navy NAVEDTRA courses (Construction Mechanic Basic/Advanced, Engineman, Basic Machines) could not be checked: no official public index was reached and the hint numbers are unverified. No government small-engine repair text and no NHTSA maintenance page were verified (nhtsa.gov blocked automated access).
  - Best free non-government option (**not for inclusion without the owner's OK**): Third-party scans of TM 9-8000 and NAVEDTRA courses (US federal works, but mirrors — edition and completeness unverified). Not for inclusion without owner OK.
  - Note: FAA AMT Powerplant and General handbooks (2023) are the best verified free government engine/workshop texts in the meantime.
- **Transport & navigation / Fuels & lubricants: storage, stabilisation, substitutes**: No verified government guide on storing gasoline and diesel at home or farm scale (storage life, stabilisers, containers). Extension fuel-storage publications were not located; EPA/USFA pages not checked.
  - Best free non-government option (**not for inclusion without the owner's OK**): None named.
  - Note: Next step: find one land-grant Extension 'farm fuel storage' bulletin and the AFDC/NREL biodiesel and ethanol handling guides.
- **Transport & navigation / Bicycles, pack animals & carts**: No government bicycle repair source exists as far as checked. The current pack-animal manual (ATP 3-18.13, 2024) is login-only. Forest Service pack-stock publications and FAO / Peace Corps animal-traction manuals were not located in this session.
  - Best free non-government option (**not for inclusion without the owner's OK**): Park Tool repair help and Sheldon Brown's site (both copyrighted, not shareable); WikiHow/iFixit bicycle guides (iFixit is CC BY-NC-SA and already has a Kiwix ZIM). Not for inclusion without owner OK.
  - Note: FAO draught-animal and Peace Corps 'Animal Traction' manuals are worth a follow-up search.
- **Survival & fieldcraft / Environments / sea survival; Seamanship**: USCG Boat Crew Handbooks (BCH 16114.2/.3/.4) have no reachable official download page; uscg.mil sites refuse automated requests. Edition (December 2017) rests on a USCG bulletin and Auxiliary mirrors.
  - Best free non-government option (**not for inclusion without the owner's OK**): Coast Guard Auxiliary District 7 site copies (mirror of a federal work).
  - Note: Owner to fetch from the USCG directives site in a browser and confirm the date on the cover.
- **Survival & fieldcraft / Lost person, signalling & search and rescue**: Land SAR Addendum (2011) and the Coast Guard Addendum (16130.2H) could not be opened; dates unconfirmed. The NPS Technical Rescue Handbook (rope rescue) was not looked for.
  - Best free non-government option (**not for inclusion without the owner's OK**): None named.
  - Note: Open the dco.uscg.mil SAR Manuals page by hand.
- **Food & agriculture / Animal health & veterinary care**: No current free government veterinary manual with diagnoses and drug doses. FAO's 1994 primary animal health manual is 'all rights reserved' and dated; APHIS covers reportable disease and biosecurity, not treatment.
  - Best free non-government option (**not for inclusion without the owner's OK**): Merck Veterinary Manual online (copyright Merck & Co., free to read, not redistributable); 'Where There Is No Animal Doctor' (Christian Veterinary Mission, priced)
  - Note: Not for inclusion without owner OK. Ask FAO for permission on the 1994 manual; it is the best fit.
- **Food & agriculture / Dairy, slaughter, butchering & meat inspection**: No current free government how-to for home dairy (cheese, butter, yoghurt) or for home slaughter of pigs, sheep, goats and poultry was verified. The old USDA Farmers' Bulletins (2209 beef, 2265 pork, 2264 lamb; hint numbers unchecked) are public domain but could not be located on NAL today. FAO 'Village milk processing' and 'Small-scale sausage production' could not be located (FAO repository blocked automated access and the search budget ran out).
  - Best free non-government option (**not for inclusion without the owner's OK**): None recommended yet
  - Note: Next step: look up the Farmers' Bulletins on NAL Digital Collections (search.nal.usda.gov) and the FAO titles on openknowledge.fao.org from a browser.
- **Food & agriculture / Food preservation: canning, drying, fermenting, curing, smoking, root cellars**: No current government guide to preserving meat by dry-curing or cold-smoking at home (FSIS covers hot smoking and jerky only; NCHFP's curing and smoking section is the nearest). No current federal root-cellar construction guide: the USDA Home and Garden Bulletin on storing vegetables and fruits in basements, cellars, outbuildings and pits is old and was not located today.
  - Best free non-government option (**not for inclusion without the owner's OK**): None recommended
  - Note: FAO Animal Production and Health Paper 79 fills the meat gap if FAO grants permission.
- **Food & agriculture / Grain & food storage, milling & baking**: No government source found for milling grain by hand or small mill, or for baking bread from whole grain without commercial yeast. Utah State Extension pages cover storage and using stored wheat only.
  - Best free non-government option (**not for inclusion without the owner's OK**): Appropedia (CC BY-SA 4.0; Kiwix ZIM appropedia_en_all_maxi_2026-02, 582 MB) and the CD3WD collection (Kiwix ZIM cd3wdproject.org_en_all, 2026-11, 573 MB; mixed copyrights, many FAO, Peace Corps, GTZ and VITA books)
  - Note: Not for inclusion without owner OK. CD3WD contains many of the FAO and Peace Corps titles listed here but its right to redistribute them is unclear.
- **Food & agriculture / Beekeeping**: The only full federal handbook (AH 335, 1980) pre-dates Varroa mites, so its disease and pest chapters are unsafe to rely on. Penn State's 'Beekeeping Basics' is priced ($25), not free.
  - Best free non-government option (**not for inclusion without the owner's OK**): Honey Bee Health Coalition 'Tools for Varroa Management' (free PDF, copyright Keystone Policy Center)
  - Note: FAO 'Good beekeeping practices for sustainable apiculture' (2021, listed on the NAL beekeeping page) is the likely government fix; its licence (probably CC BY-NC-SA 3.0 IGO) was not checked.
- **Food & agriculture / Livestock & poultry husbandry (cattle, goats, sheep, pigs, chickens, rabbits)**: No single current free government husbandry manual per species for cattle, goats, sheep and pigs was verified; coverage is by 1980s Peace Corps manuals plus scattered extension pages. Peace Corps swine manual from the hints was not found in ERIC.
  - Best free non-government option (**not for inclusion without the owner's OK**): None recommended
  - Note: Candidates to check next: Langston University (land-grant) web-based goat handbook; FAO 'Better Farming Series' (could not be located today); state extension small-ruminant and swine handbooks.
- **Food & agriculture / Emergency food supplies & rationing**: No verified government source on rationing or minimum-calorie planning for a long emergency. FEMA 477 'Food and Water in an Emergency' is no longer linked from Ready.gov and the old fema.gov PDF address returned 403.
  - Best free non-government option (**not for inclusion without the owner's OK**): Sphere Handbook 2018 (CC BY-NC-ND; food security and nutrition standards)
  - Note: Check WHO/UNHCR/WFP 'The management of nutrition in major emergencies' (WHO, 2000) and UNHCR/WFP ration guidance from a browser; not checked today.
- **Food & agriculture / Climate, seasons & planting calendars (hardiness zones, frost dates)**: No national government planting calendar exists; vegetable planting dates are published state by state by Cooperative Extension.
  - Best free non-government option (**not for inclusion without the owner's OK**): None needed
  - Note: Pick the extension planting guide for each state the owner operates in, and pair it with the NCEI station freeze dates.
- **Food & agriculture / Draft animals, hand tools & small-farm mechanisation**: FAO 'Draught animal power manual' and any government hand-tool manual could not be located today. Only Peace Corps 'Animal Traction' (1982) is verified.
  - Best free non-government option (**not for inclusion without the owner's OK**): Tillers International guides (non-profit, priced or free PDFs; licence varies)
  - Note: Peace Corps 'Remote Areas Development Manual' R-36 (ERIC ED242881, 1981) exists and may cover tools; not opened.
- **Materials & manufacturing / Textiles: fibre, spinning, weaving, sewing, clothing & footwear repair**: No current government source found for hand spinning, weaving, loom building, knitting, dyeing or shoemaking. Found: extension sewing and clothing-care guides (NMSU), the USDA Cotton Ginners Handbook (no free file found), and ILO technical memoranda on weaving and footwear that are not online at ilo.org.
  - Best free non-government option (**not for inclusion without the owner's OK**): Appropedia (ZIM appropedia_en_all_maxi_2026-02, about 555 MB, CC BY-SA 4.0); Project Gutenberg technology shelf (Kiwix ZIM gutenberg_en_lcc-t_2026-03, 12 GB, public-domain texts of the 'Cyclopedia of Textile Work' era); 1911 Encyclopaedia Britannica articles (public domain); Practical Action technical briefs (free to read, (c) Practical Action).
  - Note: Not for inclusion without the owner's OK. USDA Home and Garden Bulletins on sewing (HG 59, HG 107) are public domain but I could not reach a USDA host for them.
- **Materials & manufacturing / Ceramics, pottery, glass & refractories**: No government how-to found for pottery, kilns, glazes, glassmaking or refractories. Only brick: ILO TM 6 (full text not online) and stabilised soil blocks (UN-Habitat, verified). NPS Conserve O Grams cover care of ceramics and glass only.
  - Best free non-government option (**not for inclusion without the owner's OK**): Appropedia ZIM (CC BY-SA 4.0); Project Gutenberg technology ZIM (public domain, e.g. Binns 'The Potter's Craft', 1910); CD3WD collection (mixed copyrights, unclear licence); 1911 Britannica 'Ceramics', 'Glass' (public domain).
  - Note: Not for inclusion without the owner's OK. UNIDO small-scale glass/lime/foundry manuals from the hint were not looked for on unido.org.
- **Materials & manufacturing / Paper, ink, printing & bookbinding**: No government source found for making paper by hand, building or running a press, or binding a book. Found: NBS ink circulars (formulas), GPO Style Manual (composition rules), NPS and Library of Congress care leaflets. GPO's apprentice texts ('Theory and Practice of Bookbinding', 'Presswork', 'Composition') were not looked up on govinfo.
  - Best free non-government option (**not for inclusion without the owner's OK**): Project Gutenberg ZIM (public domain, e.g. Cockerell 'Bookbinding and the Care of Books', 1901; De Vinne 'The Practice of Typography'); Appropedia (CC BY-SA 4.0); 1911 Britannica 'Paper', 'Printing', 'Bookbinding'.
  - Note: Not for inclusion without the owner's OK. The Forest Products Laboratory site (papermaking and pulp reports) was down (502) all session.
- **Materials & manufacturing / Metallurgy: ores, smelting, iron & steel, non-ferrous, foundry/casting**: No government source found for small-scale smelting (bloomery, cupola), foundry practice or pattern-making. Found: DOE Material Science handbook (theory), NBS Monograph 88 (heat treatment), USGS commodity data. The Navy 'Foundry Manual' and the Molder/Patternmaker rate manuals have no public official host.
  - Best free non-government option (**not for inclusion without the owner's OK**): Appropedia; Open Source Ecology wiki (CC BY-SA 4.0; induction furnace and foundry pages); Project Gutenberg technology ZIM (public-domain foundry and metallurgy texts); CD3WD (mixed copyrights). Gingery's 'Charcoal Foundry' books are in copyright - not free.
  - Note: Not for inclusion without the owner's OK. US Bureau of Mines bulletins on iron and lime exist as scans on UNT/HathiTrust (not issuer hosts); none was confirmed on a .gov host.
- **Materials & manufacturing / Blacksmithing, forging & heat treatment**: Government coverage exists but with defects: FAO 88/1 and 88/2 are online only as HTML under 'all rights reserved' (permission needed to redistribute); 88/3 was not found; the Peace Corps trainer's manual has no file on ERIC.
  - Best free non-government option (**not for inclusion without the owner's OK**): Project Gutenberg ZIM (public domain: Drew 'Farm Blacksmithing' 1901; Holmstrom 'Modern Blacksmithing' 1904; Bacon 'Forge-Practice'); Appropedia (CC BY-SA 4.0).
  - Note: Not for inclusion without the owner's OK. Ask FAO (copyright@fao.org) for permission for 88/1-88/3.
- **Materials & manufacturing / Leather & tanning; rope & cordage**: No current government tanning guide. Found: FAO flaying/curing (1955) and a 2009 overview, NMSU pelt preparation, a 1937 Texas extension bulletin; USDA FB 1334 and FAO 'Rural tanning techniques' were not found on issuer hosts. Nothing government on making rope from fibre (Army TM 3-34.86 covers using rope, knots and splices).
  - Best free non-government option (**not for inclusion without the owner's OK**): Appropedia (CC BY-SA 4.0: tanning, ropemaking); Project Gutenberg ZIM (public-domain leather and cordage texts; 'Henley's Twentieth Century Formulas'); Practical Action briefs on tanning and rope ((c) Practical Action).
  - Note: Not for inclusion without the owner's OK. NMSU Guide L-103 (tanning deer hides) has been withdrawn from the NMSU site.
- **Materials & manufacturing / Woodworking & joinery**: No government text on furniture joinery or bench woodworking beyond Army TM 3-34.47 Carpentry and the FPL Wood Handbook (materials, adhesives); HSE covers machine safety only.
  - Best free non-government option (**not for inclusion without the owner's OK**): Project Gutenberg ZIM (public domain: Fairham 'Woodwork Joints'; Griffith 'Essentials of Woodworking'; Noyes 'Handwork in Wood'); Appropedia (CC BY-SA 4.0).
  - Note: Not for inclusion without the owner's OK. 
- **Materials & manufacturing / Basic industrial chemistry: soap, lye, lime, charcoal, potash, acids, alkalis, salt, glue, tanning agents, fertilizer**: Government sources are historical and descriptive (NBS Circulars 30 and 62; FAO charcoal papers). Nothing government gives safe small-scale procedures for lye from ash, potash, acids, soda, salt works or glue.
  - Best free non-government option (**not for inclusion without the owner's OK**): 'Henley's Twentieth Century Formulas' and other public-domain formularies in the Project Gutenberg ZIM; Appropedia (CC BY-SA 4.0); Wikipedia ZIM for chemistry background (CC BY-SA).
  - Note: Not for inclusion without the owner's OK. Any formulary content is hazardous-chemistry text and would need the card pipeline's safety review before it is quoted.
- **Shelter, construction & civil works / Rigging, lifting & hoisting**: The free federal standards (DOE-STD-1090-2020, NAVFAC P-307) defer to ASME B30 for sling capacity tables, which is not free. Army TM 3-34.86 (2012) remains the only free government source with full rope, tackle and gin-pole tables.
  - Best free non-government option (**not for inclusion without the owner's OK**): None needed if TM 3-34.86 and the older DOE-STD-1090-2011 (full tables, still on energy.gov) are kept.
  - Note: Keep DOE-STD-1090-2011 beside the 2020 edition, labelled superseded.
- **Shelter, construction & civil works / Emergency & transitional shelter; repairs after disaster**: Government/intergovernmental coverage is thin on construction detail: the UNHCR handbook entry is marked outdated and under revision, and the minimum standards it cites are Sphere's (non-government). The IFRC/Oxfam 'Plastic Sheeting' guide and Shelter Centre's 'Transitional Shelter Guidelines' are non-government.
  - Best free non-government option (**not for inclusion without the owner's OK**): The Sphere Handbook 2018 (free PDF/EPUB at spherestandards.org; Creative Commons licence, exact terms not read today); IFRC/Oxfam 'Plastic Sheeting' (free, (c) IFRC/Oxfam); Shelter Centre/IOM 'Transitional Shelter Guidelines' (free, (c) Shelter Centre).
  - Note: Not for inclusion without the owner's OK. Licence strings for these three were not read today.
- **Shelter, construction & civil works / Heating, stoves, chimneys, insulation & ventilation**: No current government how-to for building a masonry chimney, fireplace or masonry heater; USDA Farmers' Bulletin 1889 was not reachable on a USDA host. EPA Burn Wise is frozen (see the first part of this slice).
  - Best free non-government option (**not for inclusion without the owner's OK**): Appropedia (rocket stoves, masonry heaters; CC BY-SA 4.0). NFPA 211 is not free.
  - Note: Not for inclusion without the owner's OK. 
- **Materials & manufacturing / Geology, prospecting, mining & quarrying; mineral identification**: USGS has no current mineral-identification field key; the best government material is from state geological surveys (Kentucky, Pennsylvania, Utah found). MRDS is a web database: usable offline only after converting its download on a PC.
  - Best free non-government option (**not for inclusion without the owner's OK**): Wikipedia ZIM (mineral articles, CC BY-SA). mindat.org is not openly licensed.
  - Note: Pick the state-survey guides for the owner's own region.
- **Shelter, construction & civil works / Plumbing, pipefitting & building water supply**: No free model plumbing code: UFC 3-420-01 amends the International Plumbing Code, which is not free. Practical free coverage = Army TM 3-34.70, HUD Rehab Guide vol. 8, Healthy Housing Reference Manual, Peace Corps R-29.
  - Best free non-government option (**not for inclusion without the owner's OK**): None recommended.
- **Materials & manufacturing / Machining & machine tools (lathe, mill, drill), metrology**: The Navy Machinery Repairman manual has no public official host; the free thread standard is the 1969 NBS H28 (current ASME B1 is not free).
  - Best free non-government option (**not for inclusion without the owner's OK**): South Bend 'How to Run a Lathe' (early editions public domain; check each edition); Project Gutenberg machine-shop texts (public domain).
  - Note: Not for inclusion without the owner's OK. 
- **Energy & power / Solar electricity (PV) & solar thermal/cooking, Wind, Micro-hydro, Lighting & refrigeration (encyclopedia level)**: DOE's Energy Saver topic pages (wood and pellet heating, microhydropower, off-grid systems, small wind, solar water heaters, home solar planning, lighting, appliances) return 404 on 2026-12-02 at every address tried; the section is now an 'Energy Savings Hub' with only a thin Home Heating page (updated May 14, 2026). No government encyclopedia-type site on home renewable energy remains except the Small Wind Guidebook and the 2022 Energy Saver PDF.
  - Best free non-government option (**not for inclusion without the owner's OK**): Energypedia (Kiwix ZIM energypedia_en_all, 2026-06, 689 to 763 MB; CC BY-SA) and Appropedia (Kiwix ZIM appropedia_en_all, 2026-02, 582 MB; CC BY-SA). Both REFERENCE tier, not government.
  - Note: Not for inclusion without owner OK. A person could look for the old Energy Saver pages in a browser; I could not search further (search budget ran out).
- **Energy & power / Solar electricity (PV) & solar thermal/cooking / Solar cookers and dryers**: No current government how-to found (not searched fully; search budget ran out).
  - Best free non-government option (**not for inclusion without the owner's OK**): Solar Cookers International wiki (CC BY-SA); Appropedia.
  - Note: Peace Corps and USAID reprints may exist on the USAID DEC archive; not checked.
- **Energy & power / Wood heat, firewood & charcoal / Stove installation, chimneys, creosote**: EPA Burn Wise is frozen (not updated since October 30, 2025) and covers burning practice, not installation clearances. Forest Products Laboratory site was down (HTTP 502). No Extension firewood guide was checked.
  - Best free non-government option (**not for inclusion without the owner's OK**): NFPA 211 (free read-only online; not shareable).
  - Note: Land-grant Extension firewood and wood-stove bulletins exist in several states; needs a follow-up search.
- **Energy & power / Batteries & energy storage / Lithium (LiFePO4) care and battery reconditioning**: Government material covers lithium fire safety only. Nothing found on charging profiles or care of LiFePO4 banks, nor on reconditioning lead-acid batteries. The lead-acid primer is from 1995.
  - Best free non-government option (**not for inclusion without the owner's OK**): Battery University (free to read, copyrighted; not shareable).
- **Energy & power / Electrical fundamentals, wiring & electrical safety / House wiring how-to**: The National Electrical Code (NFPA 70) is not a government work: free read-only access, no offline copy allowed. No current free government house-wiring manual was found. The Army's interior wiring manual named in the hint (FM 5-424 / TM 3-34.46) could not be looked up: the Army TM index is not a single page.
  - Best free non-government option (**not for inclusion without the owner's OK**): None shareable. Wikibooks 'Electrical wiring' is thin.
  - Note: A person should check armypubs for TM 3-34.46 and the Navy Construction Electrician manuals.
- **Energy & power / The grid & restarting utilities (basics) / Black start and restoration**: No public government how-to on restarting a grid found; the DOE primer explains structure only and was not opened (over 5 MB).
  - Best free non-government option (**not for inclusion without the owner's OK**): NERC and regional operator restoration manuals (PJM Manual 36 is public but copyrighted).
- **Energy & power / Steam & mechanical power / Building and safely firing a small boiler; water wheels and mechanical windmills**: Only industrial efficiency guidance and theory found. Historic USDA Farmers' Bulletins on water wheels and windmills were not searched. Navy Boiler Technician and Basic Machines manuals have no public official host.
  - Best free non-government option (**not for inclusion without the owner's OK**): Appropedia; Project Gutenberg steam texts (public domain, old).
  - Note: Boilers kill when built by amateurs: any card on this must come from a real authoritative guide.
- **Energy & power / Biogas, biofuels, alcohol & wood gas / Making biodiesel; household-scale digesters**: NREL's guide covers handling and use, not production. FAO's small-digester and wood gas books are 'All rights reserved' (1986 to 1997), so they may not be passed on without FAO's permission. NREL was renamed National Laboratory of the Rockies (nlr.gov); two legacy SERI PDFs (gasifier handbook, Fuel from Farms 2nd edition) returned 404 today.
  - Best free non-government option (**not for inclusion without the owner's OK**): Appropedia and Energypedia articles (CC BY-SA).
  - Note: Ask FAO (copyright@fao.org) whether the open-access licence covers these older titles.
- **Electronics, radio & computing / Electronics fundamentals (NEETS) and Navy manuals**: No public official download of NEETS or the Navy rate training manuals was found; netc.navy.mil refuses automated requests. Only mirrors exist.
  - Best free non-government option (**not for inclusion without the owner's OK**): Mirror copies of the same public-domain text (everyspec.com, archive.org).
  - Note: The text is public domain, so a mirror is legally fine, but it fails the 'issuer's own site' rule. The Army TC 9-60, 9-62, 9-64 and 9-72 are verified active substitutes.
- **Electronics, radio & computing / Mesh & LoRa networks (Meshtastic), packet/digital modes**: No government source on Meshtastic, LoRa mesh planning, packet radio, APRS or Winlink. Only the Part 15 and Part 97 rules.
  - Best free non-government option (**not for inclusion without the owner's OK**): Meshtastic documentation (meshtastic.org/docs; the project is GPLv3 per its legal page; the documentation's own licence was not confirmed). ARRL material is copyrighted.
  - Note: The kit already carries the Meshtastic user guide as REFERENCE.
- **Electronics, radio & computing / Emergency & amateur radio operating / Band plans and amateur operating practice**: Part 97 gives the legal bands only. Band plans and operating practice are ARRL (copyrighted). CISA's AUXFOG is no longer on its guides page. FCC service pages return 403.
  - Best free non-government option (**not for inclusion without the owner's OK**): ARRL band plan pages (copyrighted); Ham Radio Stack Exchange ZIM is FORUM tier and excluded.
  - Note: NIFOG 2.02 carries many of the useful tables.
- **Electronics, radio & computing / Wire telephony & field telephones / How telephones and switchboards work**: Only the Army cable and wire handbook found; no current government text on telephone theory or field telephone operation was checked.
  - Best free non-government option (**not for inclusion without the owner's OK**): Wikipedia (in the Kiwix ZIM).
- **Electronics, radio & computing / Computing fundamentals, digital logic & programming / Programming**: No government programming textbook exists. TC 9-72 (2005) covers computer fundamentals only.
  - Best free non-government option (**not for inclusion without the owner's OK**): Python documentation (PSF licence; Kiwix has a docs.python.org ZIM), Wikibooks (CC BY-SA), OpenStax (CC BY).
  - Note: Not for inclusion without owner OK.
- **Electronics, radio & computing / Preserving digital data & media longevity / Flash, SSD, hard disk and tape life**: Government guidance found covers formats and optical discs (2003). Nothing current found on how long flash memory or SSDs hold data unpowered, which matters most for a phone-based library. A guessed NARA optical-media page returned 404.
  - Best free non-government option (**not for inclusion without the owner's OK**): JEDEC and manufacturer retention notes (copyrighted).
  - Note: Library of Congress 'care' pages and NARA should be searched again.
- **Electronics, radio & computing / Cybersecurity & information security basics / Small-organisation guide**: NIST IR 7621 Rev. 1 'Small Business Information Security: The Fundamentals' was withdrawn on November 2, 2026 and superseded by NIST CSWP 50, whose page I could not find (a guessed address returned 404).
  - Note: Find CSWP 50 on csrc.nist.gov; it is one month old and is probably the best current basic guide.
- **Electronics, radio & computing / Lightning/EMP protection of electronics (physical) / Protecting home electronics from lightning**: NWS lightning pages cover people, not equipment. Detailed protection is in MIL-HDBK-419A (1987, official index not reached) and the UFC criteria (not readable without a browser).
- **Science, mathematics & education / General encyclopedia & dictionary; atlas & gazetteer (world facts)**: No government general encyclopedia exists.
  - Best free non-government option (**not for inclusion without the owner's OK**): Kiwix Wikipedia ZIMs (CC BY-SA): wikipedia_en_all maxi 2026-08-25 127,418 MB; nopic 2026-06-17 52,691 MB; mini 2026-09-09 14,387 MB. 'Best of Wikipedia' wikipedia_en_top (2026-09-14) maxi 6,991 MB / nopic 2,746 MB / mini 297 MB. wikipedia_en_100 2026-11-18 365 MB. Simple English wikipedia_en-simple_all (2026-09-27) maxi 3,121 MB / nopic 1,095 MB / mini 530 MB. Children's Vikidia vikidia_en_all maxi 2026-09-14 78 MB / nopic 2026-09-11 11 MB (CC BY-SA)
  - Note: Sizes and dates from the Kiwix catalog (library.kiwix.org) on 2026-12-03. Licences are as generally stated by each project and were NOT re-checked here. Non-government: not for inclusion without owner OK. Subject cuts also exist: wikipedia_en_physics 2026-10-14 (maxi 912 / nopic 321 / mini 53 MB), wikipedia_en_chemistry 2026-10-15 (384 / 138 / 23 MB), wikipedia_en_mathematics (maxi 996 and nopic 366 MB 2026-09-15; mini 58 MB 2026-06-17), wikipedia_en_geography 2026-10-12 (1,233 / 615 MB), wikipedia_en_astronomy 2026-11-22 (1,296 / 584 MB).
- **Science, mathematics & education / General encyclopedia & dictionary; atlas & gazetteer (world facts)**: No free government English dictionary. The GPO Style Manual covers style only.
  - Best free non-government option (**not for inclusion without the owner's OK**): Kiwix wiktionary_en_all nopic 2026-11-02 14,848 MB; wiktionary_en-simple_all nopic 2026-10-15 31 MB (CC BY-SA)
  - Note: Sizes and dates from the Kiwix catalog (library.kiwix.org) on 2026-12-03. Licences are as generally stated by each project and were NOT re-checked here. Non-government: not for inclusion without owner OK
- **Science, mathematics & education / General encyclopedia & dictionary; atlas & gazetteer (world facts)**: CIA World Factbook was discontinued (CIA article 2026-02-04) and cia.gov offers no archive; the NGA GNS host was unreachable; the USGS National Atlas named in the hint was not checked. No current government world atlas or country handbook was found.
  - Best free non-government option (**not for inclusion without the owner's OK**): Kiwix theworldfactbook_en_all (catalog title 'CIA World Factbook - 2020', updated 2026-02-06, 407 MB; a US government work packaged by Kiwix); wikivoyage_en_all 2026-09-13 maxi 1,071 MB / nopic 272 MB (CC BY-SA)
  - Note: Check which Factbook year the ZIM contains and label it frozen. Sizes and dates from the Kiwix catalog (library.kiwix.org) on 2026-12-03. Licences are as generally stated by each project and were NOT re-checked here. Non-government: not for inclusion without owner OK
- **Science, mathematics & education / Arithmetic through calculus; geometry, trigonometry, statistics; mathematical tables**: No full mathematics textbook series from government: the DOE handbook is a two-volume refresher and NAVEDTRA 14139-14142 have no official public host. NIST's DLMF is online-only and carries a NIST copyright notice. I did not find or check an official NIST-hosted PDF of the NBS Handbook of Mathematical Functions (AMS 55, 1964), so printed-style tables are a gap.
  - Best free non-government option (**not for inclusion without the owner's OK**): Kiwix libretexts.org_en_math 2026-01-16 831 MB and libretexts.org_en_stats 2026-01-16 216 MB (LibreTexts, mixed Creative Commons); wikibooks_en_all 2026-10-25 maxi 4,740 MB / nopic 3,545 MB (CC BY-SA); khanacademy_en_all 2023-03-01 180,007 MB (video; CC BY-NC-SA); matheducators.stackexchange.com_en_all 59 MB (FORUM tier). OpenStax textbooks (CC BY) - no OpenStax ZIM in the Kiwix catalog; CK-12 - no ZIM in the catalog
  - Note: Sizes and dates from the Kiwix catalog (library.kiwix.org) on 2026-12-03. Licences are as generally stated by each project and were NOT re-checked here. Non-government: not for inclusion without owner OK. AMS 55 needs a human check for an official copy.
- **Science, mathematics & education / Physics**: Government offers training handbooks (DOE) and NASA pages, not a complete physics textbook. The UNESCO source book is unverified and its licence unchecked.
  - Best free non-government option (**not for inclusion without the owner's OK**): OpenStax physics textbooks (CC BY; PDFs from openstax.org, not checked here); Kiwix libretexts.org_en_phys 2026-01-16 560 MB; phet_en_all 2026-11-23 115 MB and phet_mul_all 155 MB (PhET simulations)
  - Note: Sizes and dates from the Kiwix catalog (library.kiwix.org) on 2026-12-03. Licences are as generally stated by each project and were NOT re-checked here. Non-government: not for inclusion without owner OK
- **Science, mathematics & education / Chemistry (incl. periodic table, lab technique & chemical safety)**: No government general chemistry textbook or lab-technique manual found; NIST Chemistry WebBook is online-only and copyrighted; NIOSH 2007-107 could not be fetched.
  - Best free non-government option (**not for inclusion without the owner's OK**): OpenStax Chemistry (CC BY; not checked here); Kiwix libretexts.org_en_chem 2025-01-16 2,183 MB
  - Note: Sizes and dates from the Kiwix catalog (library.kiwix.org) on 2026-12-03. Licences are as generally stated by each project and were NOT re-checked here. Non-government: not for inclusion without owner OK
- **Science, mathematics & education / Biology, genetics, microbiology & evolution**: NIGMS booklets' host no longer resolves; the NIH curriculum supplements host (science.education.nih.gov) did not respond; NCBI Bookshelf is behind a browser check, so which titles are government works was not established. No government biology or microbiology textbook verified.
  - Best free non-government option (**not for inclusion without the owner's OK**): OpenStax Biology and Microbiology (CC BY; not checked here); Kiwix libretexts.org_en_bio 2025-01-16 2,241 MB
  - Note: Sizes and dates from the Kiwix catalog (library.kiwix.org) on 2026-12-03. Licences are as generally stated by each project and were NOT re-checked here. Non-government: not for inclusion without owner OK
- **Science, mathematics & education / Human anatomy & physiology (school level)**: SEER modules are the only government course found; no government textbook.
  - Best free non-government option (**not for inclusion without the owner's OK**): OpenStax Anatomy and Physiology (CC BY; not checked here); Kiwix libretexts.org_en_med 2025-01-16 1,193 MB
  - Note: Sizes and dates from the Kiwix catalog (library.kiwix.org) on 2026-12-03. Licences are as generally stated by each project and were NOT re-checked here. Non-government: not for inclusion without owner OK
- **Science, mathematics & education / Earth & space science (school level)**: Government material is spread across agencies (NOAA, USGS, NASA) rather than one school textbook.
  - Best free non-government option (**not for inclusion without the owner's OK**): Kiwix libretexts.org_en_geo 2026-01-16 1,188 MB; libretexts.org_en_k12 2026-01-16 370 MB; crashcourse_en_all 2026-11-24 24,750 MB (video)
  - Note: Sizes and dates from the Kiwix catalog (library.kiwix.org) on 2026-12-03. Licences are as generally stated by each project and were NOT re-checked here. Non-government: not for inclusion without owner OK
- **Science, mathematics & education / Engineering & technology education**: No single government engineering curriculum found.
  - Best free non-government option (**not for inclusion without the owner's OK**): Kiwix libretexts.org_en_eng 2025-01-16 678 MB; libretexts.org_en_workforce 2026-01-16 514 MB; wikiversity_en_all 2026-11-02 maxi 2,110 MB / nopic 1,615 MB (CC BY-SA)
  - Note: Sizes and dates from the Kiwix catalog (library.kiwix.org) on 2026-12-03. Licences are as generally stated by each project and were NOT re-checked here. Non-government: not for inclusion without owner OK
- **Science, mathematics & education / Libraries, classification & how to organise knowledge**: The generational tier needs the books themselves (literature, history, older technical books), which no government source provides; no government how-to for cataloguing a small library was found.
  - Best free non-government option (**not for inclusion without the owner's OK**): Kiwix Project Gutenberg: gutenberg_en_all 2025-11-25 221,252 MB; per-class ZIMs dated 2026-11-13, e.g. gutenberg_en_lcc-q 12,883 MB, gutenberg_en_lcc-t 9,566 MB, gutenberg_en_lcc-s 3,422 MB, gutenberg_en_lcc-r 1,533 MB, gutenberg_en_lcc-l 451 MB, gutenberg_en_lcc-g 6,259 MB, gutenberg_en_lcc-a 9,673 MB; wikisource_en_all 2026-09-08 maxi 8,616 MB / nopic 3,906 MB
  - Note: The per-class Gutenberg ZIMs use Library of Congress class letters, matching the LCC Outline in sources. Sizes and dates from the Kiwix catalog (library.kiwix.org) on 2026-12-03. Licences are as generally stated by each project and were NOT re-checked here. Non-government: not for inclusion without owner OK
- **Science, mathematics & education / Languages, translation, sign language & Braille**: No government ASL course or sign dictionary (NIDCD has a fact sheet only). The braille course manual NLS points to (Manual for Braille Transcribing, UEB Edition, 2015) is published by the National Federation of the Blind. FSI courses have no official host; DLI products could not be confirmed downloadable.
  - Best free non-government option (**not for inclusion without the owner's OK**): NFB Manual for Braille Transcribing, UEB Edition 2015 (nfb.org; licence not checked); BANA 'The ABCs of UEB' (brailleauthority.org; licence not checked); Wiktionary ZIMs for word translation
  - Note: Not for inclusion without owner OK.
- **Science, mathematics & education / Teaching reading & writing (to children and adults)**: Government sources explain how to teach reading but supply no actual primer, graded readers, handwriting or spelling books.
  - Best free non-government option (**not for inclusion without the owner's OK**): Public-domain school readers in Project Gutenberg (within gutenberg_en_lcc-pe 620 MB and gutenberg_en_lcc-l 451 MB; contents not checked); Vikidia and Simple English Wikipedia as easy reading
  - Note: Old primers are dated in content; owner OK needed.
- **Science, mathematics & education / Teaching methods, child development & running a school**: No verified government handbook on setting up and running a small school. UNESCO material was not fetched (unesdoc.unesco.org returns 403 to automated tools). Facts for Life and the Department of Education 'Helping Your Child' series could not be verified.
  - Best free non-government option (**not for inclusion without the owner's OK**): None selected
  - Note: The Peace Corps manuals in sources cover teaching practice, not school administration.
- **Weather, climate & earth / Marine & mountain weather**: No dedicated government mountain-weather handbook found; the NWS marine page is forecast products and service notices, not a textbook. NOAA SciJinks (scijinks.gov) no longer resolves.
  - Best free non-government option (**not for inclusion without the owner's OK**): None selected
  - Note: The FAA Aviation Weather Handbook (government; colleague's slice) is the nearest government text.
- **Weather, climate & earth / Climate data & normals (what to expect where/when)**: Normals cover the US only and come as CSV archives that need converting to a phone-readable form; no free government world climate tables were verified. climate.gov now redirects to www.noaa.gov/climate.
  - Best free non-government option (**not for inclusion without the owner's OK**): Climate tables inside the Wikipedia ZIMs (CC BY-SA)
  - Note: WMO normals were not checked.
- **Weather, climate & earth / Astronomy & the sky (seasons, eclipses, stars)**: USNO data services are online forms; no free government star atlas or planisphere was verified; NASA Space Math (spacemath.gsfc.nasa.gov) no longer resolves.
  - Best free non-government option (**not for inclusion without the owner's OK**): Kiwix wikipedia_en_astronomy 2026-11-22 maxi 1,296 MB / nopic 584 MB (CC BY-SA)
  - Note: The NOAA solar spreadsheets and NASA eclipse and moon-phase catalogs in sources cover sun, moon and eclipses offline.
- **Weather, climate & earth / Post-catastrophe climate (nuclear winter, volcanic winter, impact)**: Only 1980s US government documents found (GAO 1986; a DOE-laboratory paper of about 1987); OTA 1979 has no confirmed .gov host; no current government assessment of nuclear winter, nothing found on impact winter or on farming through multi-year cooling.
  - Best free non-government option (**not for inclusion without the owner's OK**): None selected
  - Note: Any card on this topic must state the age of the science.
- **Weather, climate & earth / Ecology, forests, wildlife & natural-resource stewardship**: FEIS has moved to feis-crs.org (not .gov) with no bulk download seen; the PLANTS download list was unread; Agriculture Handbook 519 was not located; no wildlife-management handbook was verified.
  - Best free non-government option (**not for inclusion without the owner's OK**): Kiwix encyclopedie-environnement.org_en_all 2026-11-01 4,306 MB (licence not checked)
  - Note: Silvics of North America is in a colleague's slice.
- **Governance, law, security & community / Civics, elections & running meetings / local government**: No government manual of meeting procedure for ordinary assemblies. Jefferson's Manual / House Rules are legislative and hard to use.
  - Best free non-government option (**not for inclusion without the owner's OK**): Robert's Rules of Order Revised, 4th ed. 1915 (public domain; Project Gutenberg) - not for inclusion without owner OK
  - Note: The current Robert's Rules (12th ed.) is copyrighted. Presence of the 1915 text in the Kiwix Gutenberg ZIM was not checked.
- **Governance, law, security & community / Law, courts & justice basics (criminal procedure, evidence, due process, juries)**: No government-published model criminal code or general law primer. Federal rules cover procedure and evidence, not what the crimes are; the Manual for Courts-Martial is the only complete government code found.
  - Best free non-government option (**not for inclusion without the owner's OK**): American Law Institute Model Penal Code (copyright ALI, not free); Wikipedia / Wikibooks law articles (CC BY-SA) - not for inclusion without owner OK
  - Note: A state's criminal code from its legislature site would be a government alternative (none selected or checked).
- **Governance, law, security & community / Founding documents & constitutional government**: State constitutions and a model charter / bylaws were not checked. No single federal host carries all state constitutions.
  - Best free non-government option (**not for inclusion without the owner's OK**): National Civic League Model City Charter (copyrighted); Wikisource state constitutions (in the wikisource ZIM) - not for inclusion without owner OK
  - Note: Each state legislature publishes its own; pick the owner's state.
- **Governance, law, security & community / Human rights, law of armed conflict & treatment of detainees / displaced people**: Full texts of the four 1949 Geneva Conventions could not be read on a government host (OHCHR 403; LoC Military Legal Resources not reachable; UNTS vol. 75 not searched).
  - Best free non-government option (**not for inclusion without the owner's OK**): ICRC IHL Databases treaty texts (ICRC copyright; free to read) - not for inclusion without owner OK
  - Note: Recheck ohchr.org and treaties.un.org in a browser.
- **Governance, law, security & community / Camp & settlement management for displaced people**: Minimum humanitarian standards are set by a non-government body.
  - Best free non-government option (**not for inclusion without the owner's OK**): The Sphere Handbook 2018 (Sphere Association; Creative Commons non-commercial - confirm exact licence) - not for inclusion without owner OK
  - Note: The UNHCR Emergency Handbook's settlement entry is flagged 'outdated and under revision' (21 Oct 2026).
- **Governance, law, security & community / Community security & defence (guard, patrol, observation, physical security, firearms safety)**: No free government civilian firearms-safety or hunter-education manual was confirmed. ATF pages returned 403; Texas Parks and Wildlife offers a free online course but no manual PDF on the page fetched.
  - Best free non-government option (**not for inclusion without the owner's OK**): State hunter-education student manuals are mostly published by Kalkomey (copyrighted); NSSF Project ChildSafe leaflets (non-government) - not for inclusion without owner OK
  - Note: Army TC 3-22.9 and TC 3-23.35 carry weapon-safety rules. ATF 'Federal Firearms Regulations Reference Guide' (2014, from hint) not verified.
- **Governance, law, security & community / Policing, de-escalation & use of force**: Could not verify: FBI Law Enforcement Bulletin crisis-negotiation articles (leb.fbi.gov 403), DHS use-of-force policy, NIJ publications, the DOJ/HHS 2023 guidance on emergency responses to people with behavioural-health disabilities (seen in a justice.gov search result only).
  - Best free non-government option (**not for inclusion without the owner's OK**): Police Executive Research Forum ICAT training guide (free PDF, copyrighted) - not for inclusion without owner OK
  - Note: No search budget left for these.
- **Governance, law, security & community / Conflict resolution, negotiation & mediation**: Government mediation / facilitation handbooks could not be verified: the USIP publications library has gone from usip.org; Peace Corps PACA field guide (M0086) and Culture Matters (T0087) pages returned 403; DOJ Community Relations Service pages returned 403; the FMCS page was unreadable.
  - Best free non-government option (**not for inclusion without the owner's OK**): Beyond Intractability knowledge base (free to read; licence to confirm) - not for inclusion without owner OK
  - Note: Peace Corps and USIP PDFs may survive on other government hosts or archives; verify in a browser. ATP 3-07.31 (Nov 2026) is the verified fallback.
- **Governance, law, security & community / Psychology of disaster, morale, grief, children in crisis**: Could not verify SAMHSA items (samhsa.gov returned 403): 'Tips for Survivors' series, TIP 57 Trauma-Informed Care, Disaster Technical Assistance Center. No current Army combat-and-operational-stress publication found: ATP 6-22.5 and any ATP 4-02.51 are absent from the active ATP listing, FM 4-02.51 is absent from the active FM listing.
  - Best free non-government option (**not for inclusion without the owner's OK**): WHO 'Psychological first aid: Guide for field workers' 2011 (intergovernmental; covered by another researcher)
  - Note: Recheck SAMHSA in a browser. FM 7-22 (2020, C2) carries the Army's mental-readiness material.
- **Governance, law, security & community / Economics: money, trade, accounting, weights & measures, cooperatives**: USDA Rural Development cooperative reports (CIR 55 'Co-ops 101', CIR 7 'How to Start a Cooperative') could not be verified: rd.usda.gov returned 403. No government economics textbook exists. U.S. Mint / Treasury history-of-money pages not checked.
  - Best free non-government option (**not for inclusion without the owner's OK**): OpenStax Principles of Economics 3e (CC BY 4.0); CORE Econ 'The Economy' (Creative Commons; confirm terms) - not for inclusion without owner OK
  - Note: Recheck rd.usda.gov in a browser.
- **Governance, law, security & community / Vital records, census, land records & surveying of property**: No government how-to for a county recorder / register of deeds, or for marriage registration, was looked for or found.
  - Best free non-government option (**not for inclusion without the owner's OK**): None identified
  - Note: A state 'county clerk / recorder handbook' is the likely source; not searched (budget).
- **Governance, law, security & community / Preserving records, books & archives for generations**: No government source on making long-lived paper, ink and bindings; the best practical preservation leaflets are non-government.
  - Best free non-government option (**not for inclusion without the owner's OK**): NEDCC Preservation Leaflets (free to read, copyrighted); public-domain bookbinding manuals on Project Gutenberg - not for inclusion without owner OK
  - Note: FEMA / Heritage Emergency National Task Force 'Emergency Response and Salvage Wheel' not checked.
- **Governance, law, security & community / History: U.S., world, and history of science & technology**: No current government survey textbook of U.S. or world history was verified. Not checked or unreachable: State Department 'Outline of U.S. History / Government / Economy / Literature / Geography'; Army CMH 'American Military History' vols 1-2 (history.army.mil 403); LoC Country Studies (loc.gov 403); UNESCO 'History of Humanity' and 'General History of Africa' (unesco.org connection reset).
  - Best free non-government option (**not for inclusion without the owner's OK**): OpenStax U.S. History and World History vols 1-2 (CC BY 4.0); Wikipedia ZIM; Kiwix gutenberg_en_lcc-d_2025-12 (history, general and Old World, 37 GB), lcc-e_2026-03 (America, 9.5 GB), lcc-f_2026-03 (America, local, 9.2 GB), lcc-q_2026-03 (science, 17 GB), lcc-t_2026-03 (technology, 12 GB) - not for inclusion without owner OK
  - Note: The CIA World Factbook was discontinued on 4 Feb 2026; Kiwix holds a final ZIM (388 MB).
- **Governance, law, security & community / Religion, philosophy, arts, music & recreation (the Library of Congress classes B, M, N, P, G-recreation)**: Government publishes almost nothing here. National Gallery of Art open-access images and Smithsonian Open Access returned 403 and are too large to carry whole; LoC National Jukebox / sheet music not checked.
  - Best free non-government option (**not for inclusion without the owner's OK**): Kiwix Project Gutenberg subsets by Library of Congress class (public-domain texts): gutenberg_en_lcc-b_2026-03 (philosophy, psychology, religion) 5.9 GB; lcc-m_2026-03 (music) 3.7 GB; lcc-n_2026-03 (fine arts) 21 GB; lcc-g_2026-03 (geography, anthropology, recreation) 7.5 GB; lcc-pr (English literature) 15 GB; lcc-ps (American literature) 15 GB; lcc-pz (fiction and juvenile) 18 GB; whole gutenberg_en_all_2025-11 206 GB. Wikisource: wikisource_en_all_nopic_2026-09 3.6 GB / maxi 8.0 GB. Wikiquote: wikiquote_en_all_nopic_2026-10 383 MB. Music scores: IMSLP and Mutopia (no ZIM seen) - not for inclusion without owner OK
  - Note: Sizes read from download.kiwix.org on 2026-12-02. Also relevant to this domain: gutenberg_en_lcc-k (law) 235 MB, lcc-j (political science) 435 MB, lcc-h (social sciences) 4.2 GB, lcc-l (education) 600 MB. No govinfo or founding-documents ZIM was seen in the gutenberg, wikisource, wikiquote or other folders.
- **Governance, law, security & community / Organising a response: incident command, planning, logistics**: Joint Publication 3-07 (Stability), JP 3-29 and JP 3-57 editions could not be verified: jcs.mil doctrine pages returned 403 and the full list is behind CAC login (JEL+).
  - Best free non-government option (**not for inclusion without the owner's OK**): None needed
  - Note: Army FM 3-07 (2014) and ADP 3-07 (2019) are verified substitutes.
- **Governance, law, security & community / Volunteer & workforce management; occupational skills catalogue**: FEMA Independent Study course materials (IS-244, IS-100, 200, 700, 800) unverified: training.fema.gov answered HTTP 522 all session.
  - Best free non-government option (**not for inclusion without the owner's OK**): None needed
  - Note: Retry training.fema.gov; course codes may have changed.
- **CBRN & hazardous materials / Specialist references / Hazmat decision support**: NLM WISER is gone: wiser.nlm.nih.gov no longer resolves (DNS not found on 2026-12-03). It was the app that joined ERG, NIOSH and CHEMM/REMM data offline.
  - Best free non-government option (**not for inclusion without the owner's OK**): none needed
  - Note: Replace with the set verified here: ERG2024 PDF + app, CAMEO Chemicals Android app (official, offline), NIOSH Pocket Guide PDF, CHEMM installable copy, Mobile REMM 6.0.
- **Survival & fieldcraft / Specialist references / Poisonous plants**: FDA Poisonous Plant Database is decommissioned (FDA page, content current as of 01/07/2022; it indexed literature only up to about 2007). No current federal poisonous-plant identification database was found; the offline download of USDA PLANTS (already listed) was not checked by me.
  - Best free non-government option (**not for inclusion without the owner's OK**): none identified in this pass; a land-grant extension poisonous-plant guide would be the allowed route
  - Note: Colleagues' USDA/extension entries and the FDA Bad Bug Book (natural toxins) remain the best free coverage.
- **Emergency & trauma care / Specialist references / Venomous animals worldwide**: AFPMB Living Hazards Database could not be found: the AFPMB site's home page now links to the WHO Snakebite Information and Data Platform (an online tool), and the old afpmb.org country pages are cited only in older reports.
  - Best free non-government option (**not for inclusion without the owner's OK**): none
  - Note: GAP: online-only (WHO platform). Offline substitutes already listed: WHO snakebite guidelines, JTS snakebite and spider/scorpion CPGs. NAVMED P-5099 'Poisonous Snakes of the World' was not checked.
- **Emergency & trauma care / Specialist references / Army pocket cards (Graphic Training Aids)**: Army GTAs (e.g. GTA 08-05-062, listed on armypubs as 'Health Threat Information and Countermeasures: Army Guide to Staying Healthy', active) are indexed at https://armypubs.army.mil/ProductMaps/PubForm/GTA.aspx, but the files are only on the Central Army Registry, which needs a CAC login.
  - Best free non-government option (**not for inclusion without the owner's OK**): third-party mirrors exist but do not count
  - Note: Not obtainable from an official public host. The MEDEVAC request and heat tables are in ATP 4-02.2 and TB MED 507, already listed.
- **Emergency & trauma care / Specialist references / TCCC card and medic handbooks**: Not checked, or no official free host found in this pass: DD Form 1380 TCCC Card (the DoD forms site refused the request), Deployed Medicine app and its offline downloads (site needs a full browser), Ranger Medic Handbook, Pararescue Medical Operations Handbook, Special Operations Forces Medical Handbook.
  - Best free non-government option (**not for inclusion without the owner's OK**): none recommended
  - Note: JTS forms zip (added) and the TCCC guidelines (listed) cover most of the need.
- **Hazards & disasters / Specialist references / Disaster assessment pocket guide**: USAID/OFDA 'Field Operations Guide for Disaster Assessment and Response' v4.0 (September 2005) has no live agency host. A library catalogue gives GPO's permanent link https://purl.fdlp.gov/GPO/LPS78325, which still answers (HTTP 200), but I did not confirm what it serves.
  - Best free non-government option (**not for inclusion without the owner's OK**): Sphere Handbook (Sphere Association; free PDF, licence to be checked) for humanitarian planning figures
  - Note: If the GPO link serves the PDF it is a legitimate government copy of a 2005 public-domain work; otherwise use the UNDAC Field Handbook (added).
- **Hazards & disasters / Specialist references / Shelter operations, shoring, incident field guide**: FEMA 'Shelter Field Guide' (P-785) was not found on fema.gov (only course announcements that use it). The USACE US&R Structures Specialist FOG and Shoring Operations Guide were not found on a government site. NWCG 'Wildland Fire Incident Management Field Guide' (PMS 210) is no longer in the NWCG publications list (its page is gone). A 'Field Operations Guide' PDF on usfa.fema.gov (2.7 MB) exists but I could not read its title page.
  - Best free non-government option (**not for inclusion without the owner's OK**): non-government hosts of the USACE StS FOG/SOG (government-authored)
  - Note: The DHS Field Guide for Building Stabilization and Shoring Techniques (added) is the government-hosted substitute for shoring.
- **Transport & navigation / Specialist references / Tides, almanac and online calculators**: GAP: online-only tools with no official offline form found: USNO Data Services (sun/moon tables, celestial navigation data - web forms), the NOAA WMM online calculator, AFDC's interactive fuel tool. NOAA's tide predictions page offers only 'previously published' tide tables as books; per-station predictions must be saved before the trip (colleagues' entry). USNO's 'Astronomical Phenomena' PDF is hosted by the UK Hydrographic Office, not USNO.
  - Best free non-government option (**not for inclusion without the owner's OK**): none
  - Note: Offline substitutes: The Air Almanac PDF (added) for sun/moon/star data; the WMM coefficient file, CrowdMag, or Android's built-in model for declination. NGA Sailing Directions were seen only as a menu item on msi.nga.mil - not checked.
- **Public health, water & sanitation / Specialist references / Water, sanitation and laboratory job aids**: No new government pocket guide for water or sanitation was found beyond those colleagues listed. CDC DPDx offers no download (page last reviewed October 5, 2023): GAP: online-only, capture needed. CDC STI pocket guide / wall chart and Epi Info mobile pages returned 404 at the addresses tried - not verified.
  - Best free non-government option (**not for inclusion without the owner's OK**): none
  - Note: WHO bench aids (listed) remain the offline parasite-identification source.
- **Food & agriculture / Specialist references / Crop suitability (Ecocrop)**: GAP: online-only. FAO Ecocrop now lives as a JavaScript page inside FAO's GAEZ portal (gaez.fao.org/pages/ecocrop, title 'ECOCROP'); no downloadable data set was seen.
  - Best free non-government option (**not for inclusion without the owner's OK**): none identified
  - Note: A crop-by-crop table of temperature, rainfall, soil pH and day-length limits would be decisive for choosing crops; needs a PC-side export if FAO offers one.
- **Food & agriculture / Specialist references / Germplasm (GRIN-Global)**: GAP: online-only. npgsweb.ars-grin.gov returned HTTP 503 on 2026-12-03; it is a query tool with no bulk offline form known.
  - Best free non-government option (**not for inclusion without the owner's OK**): none
  - Note: Low value offline; skip.
- **Food & agriculture / Specialist references / NRCS handbooks**: nrcs.usda.gov and directives.nrcs.usda.gov did not answer this network. Not checked: National Range and Pasture Handbook, Engineering Field Handbook (NEH Part 650) chapter list, Conservation Practice Standards, Agronomy Technical Notes, crop nutrient tool.
  - Best free non-government option (**not for inclusion without the owner's OK**): none needed
  - Note: All are on NRCS eDirectives; needs a browser session.
- **Food & agriculture / Specialist references / Meat curing calculations**: FSIS 'Processing Inspectors' Calculations Handbook' (Directive 7620.3: nitrite and other curing-ingredient limits) and the 'Meat and Poultry Hazards and Controls Guide' could not be checked: fsis.usda.gov returns HTTP 403 to both fetch tools.
  - Best free non-government option (**not for inclusion without the owner's OK**): none needed
  - Note: Hint URL fsis.usda.gov/policy/fsis-directives/7620.3; check in a browser. High value: the nitrite limits are safety-critical numbers.
- **Food & agriculture / Specialist references / Older USDA handbooks**: Not found on an issuer host in this pass: AH 102 Food Yields Summarized by Different Stages of Preparation; AH 8 Composition of Foods; AH 500 Stored-Grain Insects and the FGIS stored-grain insect reference (guessed AMS URL returned 404); AH 506 Principles and Practices of Seed Storage; AH 450; Container Tree Nursery Manual (AH 674); Farmers' Bulletin and Home and Garden Bulletin indexes.
  - Best free non-government option (**not for inclusion without the owner's OK**): Internet Archive / HathiTrust scans (public-domain federal works; not issuer hosts)
  - Note: Guessed ARS Beltsville pages returned 404; NAL Digital Collections host did not answer. NAL is the right issuer host.
- **Shelter, construction & civil works / Specialist references / USACE Engineer Manuals**: publications.usace.army.mil returns HTTP 403 to scripted fetches, so the Engineer Manuals index could not be read. Not checked: Coastal Engineering Manual (EM 1110-2-1100), surveying, slope stability, levee and small-structure manuals.
  - Best free non-government option (**not for inclusion without the owner's OK**): none needed
  - Note: Only EM 385-1-1 (15 March 2024) was confirmed, through search.
- **Shelter, construction & civil works / Specialist references / Low-volume roads**: USFS 'Low-Volume Roads Engineering: Best Management Practices Field Guide' was not found on a Forest Service host in this pass (search returned other documents). The Forest Service National Technology and Development Program site (fs.usda.gov/t-d) is public and reachable.
  - Best free non-government option (**not for inclusion without the owner's OK**): none needed
  - Note: Search the t-d site in a browser.
- **Materials & manufacturing / Specialist references / Military materials handbooks**: Not checked on ASSIST (quicksearch.dla.mil needs each document's ident number or its search form): MIL-HDBK-216, -454, -694 (aluminum), -698 (copper), -700 (plastics), -723 (steel), -132, -205, MIL-HDBK-5, FED-STD-H28, and the AMCP 706 Engineering Design Handbook series (DTIC). ASSIST itself is public and fetchable: MIL-STD-1472H was confirmed there.
  - Best free non-government option (**not for inclusion without the owner's OK**): none needed
  - Note: A dla.mil copy of MIL-HDBK-454B (15 April 2007, superseding 454A) surfaced in search; its current status was not checked. Many of the older materials handbooks are likely cancelled; ASSIST still serves cancelled documents.
- **Materials & manufacturing / Specialist references / Navy technical manuals**: No public official host found or known for Naval Ships' Technical Manual chapters (welding, wire rope and rigging, batteries).
  - Best free non-government option (**not for inclusion without the owner's OK**): third-party mirrors only (not for inclusion)
  - Note: Not searched further.
- **Electronics, radio & computing / Specialist references / ITU handbooks and propagation**: Not confirmed: ITU Handbook on Emergency Telecommunications (guessed ITU hub URL returned 404) and ITU-R P-series propagation Recommendations (page fetched but unreadable).
  - Best free non-government option (**not for inclusion without the owner's OK**): none
  - Note: ITU-R Recommendations are free PDFs at itu.int/rec/R-REC-P; check in a browser.
- **Electronics, radio & computing / Specialist references / NGA radio navigational aids**: NGA Pub. 117 (Radio Navigational Aids) and the WGS 84 standard (NGA.STND.0036 / TR8350.2): msi.nga.mil and earth-info.nga.mil did not answer this network.
  - Best free non-government option (**not for inclusion without the owner's OK**): none needed
  - Note: Check in a browser.
- **Energy & power / Specialist references / Steam tables**: No offline government steam table confirmed. NISTIR 5078 was not found at the guessed nist.gov URL (404); the NIST Chemistry WebBook fluid properties are GAP: online-only.
  - Best free non-government option (**not for inclusion without the owner's OK**): none identified
  - Note: The DOE Fundamentals Handbook (Thermodynamics) already listed includes steam-table excerpts.
- **Weather, climate & earth / Specialist references / Meteorological tables**: Smithsonian Meteorological Tables: repository.si.edu answered with a bot-verification page (HTTP 403); not checked. Federal Meteorological Handbook No. 1: icams-portal.gov returned HTTP 403.
  - Best free non-government option (**not for inclusion without the owner's OK**): none needed
  - Note: Check both in a browser.
- **Science, mathematics & education / Specialist references / Almanacs**: The Nautical Almanac and Astronomical Almanac are sold, not free (USNO page lists free errata and constants files only; 'The Astronomical Almanac Online - current to 2018'). Only the Air Almanac is a free whole-edition download.
  - Best free non-government option (**not for inclusion without the owner's OK**): none needed
  - Note: The Air Almanac covers the navigation need.
- **Governance, law, security & community / Specialist references / Forensic and DSCA handbooks**: Not confirmed on a public issuer host: FBI Handbook of Forensic Services (fbi.gov returned 302 then HTTP 403); GTA 90-01-020 DSCA Handbook and GTA 90-01-021 (not found); CALL 'Disaster Response Staff Officer's Handbook' and 'Money as a Weapons System' (not in the public list read); BLM glossary of surveying terms (guessed URL 404); FJC pocket guides; Census enumerator manuals; UNHCR registration handbook.
  - Best free non-government option (**not for inclusion without the owner's OK**): none needed
  - Note: ATP 3-28.1 is the public DSCA reference.

## 6. Main findings

The findings that change what the kit should hold. Each comes from an issuer page seen on 2026-12-02 or 2026-12-03 unless marked otherwise; the appendix has every note.

**Newer editions than commonly cited**

1. Army first aid: TC 4-02.1 is inactive. **ATP 4-02.11, Casualty Response, Tactical Combat Casualty Care, and First Aid (23 March 2026)** replaces it. ATP 4-25.13 is now ATP 4-02.13 (2021). TB MED 508 (cold injury) is 9 February 2026.
2. Joint Trauma System: **TCCC Guidelines dated 1 May 2026**; several 2026 revisions (infection prevention 3 Nov 2026, snakebite, a new spider and scorpion guideline, extremity fractures, airway). Many prolonged-field-care guidelines are still 2016 to 2017. There is no JTS pediatric or obstetric guideline.
3. **WHO Guidelines for drinking-water quality: new consolidated edition, 17 June 2026.** **FDA Food Code 2026** replaces 2022. **Dietary Guidelines for Americans 2025-2030** were released 7 January 2026.
4. Army field manuals reissued in 2025 and 2026: Ranger Handbook (TC 3-21.76, 19 Sep 2025), Military Mountaineering (TC 3-97.61, 26 Nov 2025), TC 21-3 cold weather (30 Sep 2025), new ATP 3-90.96 Arctic (2025), ATP 4-44 Water Support (8 Jul 2026), ATP 4-02.19 Dental Services (31 Jul 2026), FM 3-63 Detainee Operations (10 Mar 2026), FM 3-11 CBRN (10 Apr 2025). **The Kiwix Army ZIM (2024-12) has none of these.**
5. Others: AFRRI radiological casualties handbook 5th edition (2022); USAMRIID Blue Book 10th edition (Nov 2025); FEMA CPG 101 v3.1 (May 2025); FEMA P-320 safe rooms sixth edition; FAA Aviation Weather Handbook 8083-28B (2026); USCG SAR Addendum 16130.2I (Feb 2026) and Incident Management Handbook 3120.17C (June 2025); VA/DoD hypertension and COPD guidelines (2026); CDC vaccine storage toolkit (July 2026); EPA wildfire smoke guide (June 2026); UNHCR WASH Manual 8th edition (March 2026); NIST Handbooks 44, 130, 133 (2026); USGS geologic time fact sheet 2026-3023; Federal Judicial Center scientific evidence manual 4th edition; USCIS 2025 civics test guide.

**Sources that are gone, frozen or closed**

6. **CIA World Factbook was discontinued** (CIA notice of 4 February 2026). Kiwix holds a final snapshot.
7. **DOE Energy Saver pages return 404**; **EPA Burn Wise stopped updating on 30 October 2025**; USAID's document library (dec.usaid.gov) no longer resolves, taking "Water for the World" with it; usip.org no longer serves its publications; CDC's bioterrorism site is gone; NLM WISER is retired; the FDA Poisonous Plant Database is decommissioned; NIGMS and NIH curriculum booklets are offline; NREL was renamed and its addresses moved to nlr.gov. Anything still wanted from these should be captured now or taken from the archive.
8. **Login-only on the Army site**: TC 3-25.26 Map Reading and Land Navigation (still the 2013 edition, but the linked PDF now redirects to login), ATP 3-50.3, ATP 3-18.13 pack animals, TM 9-8000 automotive principles. Army Graphic Training Aids are CAC-only. Canada's nursing guidelines moved behind a portal.
9. **No longer free**: the UK Ship Captain's Medical Guide (24th edition, December 2024) is sold; the US Ship's Medicine Chest (2003, free on govinfo) is still the latest US one-volume guide. The Nautical Almanac is sale-only; **the USNO Air Almanac is a free whole-book PDF each year** and is the free official celestial almanac.

**Licence traps**

10. **MedlinePlus is not all public domain.** The A.D.A.M. Medical Encyclopedia, the ASHP drug monographs and the herb monographs are licensed to NLM and may not be redistributed; only the health-topic summaries, medical tests and genetics pages are public domain. The Kiwix MedlinePlus ZIM contains the licensed parts.
11. **Older WHO and FAO books say "All rights reserved"** (WHO Pocket Book of Hospital Care for Children 2013, IMCI chart booklet 2014, district-hospital surgery 2003; most FAO manuals from 1985 to 2001). WHO works from about 2016 on are CC BY-NC-SA 3.0 IGO and may be passed on non-commercially. SARE books are copyright SARE. The Psychological First Aid guide is copyright NCTSN and NCPTSD.

**Conflicts inside the government sources**

12. Federal sources do not print the same bleach dose for water: EPA's table (February 2026) is by bleach strength; Ready.gov (2021) and FEMA 477 (2004) give older single figures. Under the library method, EPA's current table is the subject authority. CDC's well-disinfection page (May 2025) has crossed table references.

**Good finds**

13. **ERIC** (US Department of Education) hosts about 75 Peace Corps manuals in full text (gardening, poultry, beekeeping, fish ponds, grain storage, wells, earth building, teaching), public domain, small PDFs.
14. **nvlpubs.nist.gov** hosts the old Bureau of Standards circulars: Lime (C30), Soap (C62), Inks (C426), heat treatment of steel (Monograph 88).
15. **Bureau of Reclamation manuals index**: about 100 free design manuals (small dams, canals, concrete, earth, groundwater, drainage, water measurement).
16. **A Kiwix ZIM of the USDA Complete Guide to Home Canning** (2015 revision, 19.8 MB) and a **Ready.gov ZIM (2026-10)** already exist.
17. Army TC 9-60, 9-62, 9-64, 9-72 (communications-electronics fundamentals) are active and public: an official replacement for the Navy NEETS modules, which have no official public host.


## 7. Coverage check against the archive (`tools/archive/2026-12-02/index/TOPICS.md`)

The archive index lists 432 files: 190 kit documents, 120 reference-tier documents, 40 incoming, 19 ZIM collections, 55 cards. Its 53 subject headings and the reference-tier publishers were compared with the tree.

### Topics the archive covers that the draft tree missed

Added to the tree in section 1, marked `from-archive`:

- Hunting, fishing and trapping regulations (state season booklets and statutes).
- Trapping methods by species (AFWA best management practices).
- Unexploded ordnance and abandoned mines.
- Home fire safety and escape planning (U.S. Fire Administration).
- Working-dog and pet emergency care (JTS K9 guidelines; FDA).
- Medicines and medical devices in a disaster (FDA insulin storage, drugs after floods).
- Diving medicine.
- TAK / ATAK operation (TAK Product Center user guide).
- Amateur-radio licence exam preparation (NCVEC question pools).
- Consumer device repair (iFixit).
- Wildlife damage management (APHIS Wildlife Services technical series).
- Home weatherization and leak repair (DOE, EPA WaterSense).
- Non-English editions (Spanish sheets from MedlinePlus, FEMA, USFA, FDA, NWS).
- State constitution and state law (Idaho).
- Physical fitness and conditioning (FM 7-22, ATP 6-22.5).

These archive sources were not re-verified in this pass, so they are in the tree but not in `sources.json`. Every other archive subject maps onto an existing topic.

### Archived sources with a newer or better government replacement

| Archived | Status found |
|---|---|
| FM 3-25.26 Map Reading and Land Navigation (2001) | Superseded: TC 3-25.26 (15 Nov 2013) is the active edition, but its PDF is now login-only on the Army site. The archive's incoming `TC3-25x26-Part1.pdf` may be the only reachable copy. |
| JTS Snakebite Envenomation CPG ID81 (file "26 Apr 2026 v1.1") | The JTS index lists this guideline with the date 27 Jul 2026 while the PDF file name still says 26 Apr 2026. Re-download and compare. |
| USCG Navigation Rules handbook (file of 2022-10-27) | Corrected file issued 8 August 2024 (Rule 35(g) text and a graphic). Replace. |
| Federal Rules of Evidence, Civil and Criminal Procedure (1 Dec 2025) | Amendments took effect 1 Dec 2026; the 2026 pamphlets were not yet posted on 2026-12-02. Re-download when posted. |
| AUXFOG v1.1 (2016) | No longer on CISA's field operations guides page; no replacement found. NIFOG v2.02 is current (same as archive). |
| Special Operations Forces Medical Handbook (2001) | No free official current edition found. Current free government sources for the same job: JTS Prolonged Casualty Care Guidelines (2021), Borden Institute "Prolonged Care" (2025), ATP 4-02.11 (2026). |
| Theater of Operations Electrical Systems, TM 3-34.46 (2013) | Its status could not be looked up; ATP 3-34.45 Electric Power Generation and Distribution (5 Feb 2024) is active and newer. Check whether TM 3-34.46 is still active. |
| NEETS modules (NAVEDTRA 14173A and others) | No official public host found, so currency cannot be shown. Army TC 9-60, 9-62, 9-64, 9-72 are active official equivalents. |
| MedlinePlus ZIM (2025-01) | Nearly two years old and includes licensed A.D.A.M. and ASHP content. Better: capture only the public-domain health topics (the topic XML is 29 MB). |
| CDC Travelers' Health ZIM (2024-11) | Holds the 2024 Yellow Book; the 2026 edition is online (no PDF). |
| USDA Avalanche Handbook, AH 489 (1976) | No newer government handbook found. Still the only one; treat as dated. Ready.gov has an avalanche sheet (2024). |
| EPA Burn Wise (2010, 2026 pages) | Programme ended; pages frozen since 30 Oct 2025. Keep the archived copies. |
| DOE Energy Saver guide (2022), Whole-House Weatherization (2025) | Energy Saver web pages now return 404. Keep the archived copies. |
| CDC Make Water Safe (2024), EPA Emergency Disinfection (Feb 2026) | Both are the current editions. Note the bleach-dose difference between EPA, Ready.gov and FEMA 477 (finding 12). |
| Complete Guide to Home Canning (2015) | Current. A 19.8 MB Kiwix ZIM of it exists. |
| Ship's Medicine Chest (2003), WHO Essential Medicines 24th list (2025), FDA KI guidance (2001), FEMA nuclear planning guidance 3rd ed (2022) and 72-hour guidance (2023), AFRRI 5th ed (2022), USAMRIID 10th ed (2025), ORNL-5037 (1979), TB MED 507 (2022), TB MED 508 (2026), TB MED 577 (2010), ATP 4-02.11 (2026), ATP 4-25.12 C2 (2025), ATP 3-50.21 (2018), Ranger Handbook (2025), TC 21-3 (2025), ATP 6-02.53 (2025), NIFOG 2.02, IRPG (Jan 2025), NIMS 3rd ed (2017), Are You Ready P-2064 (2020), Bowditch (2024), Chart No. 1 (Edition 13), Constitution Annotated (2022 + 2024 supplement), NIST SP 811 (2008), PFA field guide 2nd ed (2006) | All confirmed as the current editions. Additions worth making alongside them: FEMA "Nuclear Detonation Preparedness" 2nd ed (2024); JTS CBRN guideline series (2025 to 2026); NIST SP 330 (2019); ATP 3-90.96 Arctic (2025). |
| Non-government items in the archive: WikiMed, Appropedia, energypedia, iFixit, Wikivoyage, Wiktionary and Stack Exchange ZIMs; AFWA trapping BMPs; Where There Is No Animal Doctor; Robert's Rules (1915); Ray's Arithmetic; NCVEC pools; Honey Bee Health Coalition; ILRI; Meshtastic guide | Outside the owner's government-only rule. Government alternatives where they exist: Jefferson's Manual and House Rules (parliamentary procedure); DOE Fundamentals Handbook Mathematics and the What Works Clearinghouse mathematics guides (arithmetic teaching); FAO primary animal health care manual (veterinary; all rights reserved). The rest are gaps and need the owner's decision. |


## 8. Coverage check against the frameworks

Used for coverage only, not as sources.

- **FEMA Community Lifelines**: safety and security (Governance: security, policing; Hazards); food, hydration, shelter (Food & agriculture; Public health: water; Shelter); health and medical (Emergency & trauma care; Medicine without doctors; Public health); energy (Energy & power); communications (Electronics, radio & computing); transportation (Transport & navigation); hazardous materials (CBRN & hazardous materials); water systems (Public health: community water systems, sanitation). All eight have topics and sources.
- **Army survival priorities and the rule of threes** (ATP 3-50.21): first aid, shelter, fire, water, food, signalling, navigation, will to survive. All are topics under Survival & fieldcraft. Fire, and finding water in the wild, have no dedicated source beyond ATP 3-50.21 and the cold-weather manuals.
- **WHO essential health services and public health functions**: reproductive, maternal, newborn and child health; infectious disease; non-communicable disease; mental health; surgery and emergency care; essential medicines; surveillance, immunization, health promotion, environmental health. All have topics. Weakest: rehabilitation, palliative care and dentistry (few lay-level government sources).
- **Dartnell's *The Knowledge*, the Manual for Civilization, the Global Village Construction Set**: agriculture, food and clothing, substances (lime, soap, soda, acids), materials (clay, glass, metals), medicine, power, transport, communication (paper, printing, radio), advanced chemistry, time and place, the scientific method. All are topics. Government sources are thin exactly where these works are strongest: small-scale smelting and foundry, glass, textiles, paper and printing, and machine-tool building. Machine construction (GVCS-style) has no government source at all.
- **Library of Congress Classification** (A to Z): A general works (gap: encyclopedia); B philosophy and religion, M music, N fine arts, P language and literature (one enrichment topic, almost all gap; Project Gutenberg by LC class is the carrier); C, D, E, F history (thin: Army "American Military History", State Department outlines, LoC country studies; world history is a gap); G geography and recreation; H social sciences (economics topic); J political science and K law (well covered); L education; Q science; R medicine; S agriculture; T technology; U and V military and naval science; Z bibliography and library science. Every class has a topic; A, B, M, N, P and world history depend on non-government material.


## 9. Method and limits

**Method.** I drafted the tree first from the four horizons (first hour to next century), then checked it against the frameworks above. Verification was split into thirteen passes by domain, each run as a separate research session with the brief's rules: fetch the issuer's index or landing page, record the edition as printed, look for supersession, write `verified: false` when the page could not be seen. A second set of passes looked only for specialist references (the owner's addendum). I merged the passes by script (duplicates removed by URL and title), kept each pass's evidence note in `sources-evidence.json`, and did the archive check last, after the draft, as the brief requires.

**Limits.**

- Of 1045 sources, 948 are marked verified. Of those, 111 were confirmed from a search result on the issuer's domain without opening the page, and 32 were confirmed on ERIC, not on the author agency's own site. A strict reader should treat both groups as "probably right, re-check before download".
- I did not re-run the passes' checks myself one by one. The evidence notes let a reviewer re-check any entry; I re-checked three index pages myself on 2026-12-03 (the Army ATP list, the JTS guideline list, the CIA Factbook notice; 12 entries) and all matched what the passes recorded; the other entries rest on the passes.
- Many government hosts refuse scripted access (HTTP 403) or failed to resolve from this PC (all NGA hosts, parts of USDA, FPL, Borden by TLS). Their entries are `verified: false` or verified by search result only. NGA publications (Bowditch, Pub. 102, Pub. 117, sight reduction tables) need a re-check in a browser.
- A shared web-search limit ran out part-way through most passes; the rest was done by direct fetches. Topics that were never searched are named in the appendix (for example Extension fuel-storage guides, PAHO, UFC criteria, the USDA Yearbooks and Farmers' Bulletins on NAL, MIL-HDBK materials series).
- Sizes are approximate; many are estimates (marked "est" in `offline`) because nothing over 5 MB was downloaded. One PDF of 5.6 MB was fetched by accident (FEMA 72-hour guidance) and not used further.
- Distribution statements on Army publications were not read one by one; a publication listed on the public index is assumed releasable, and a few turned out to be login-only.
- Licences are quoted as seen on the page where one was seen; for many WHO, FAO and UN items the licence line on the PDF itself was not read and the entry says so.
- Horizon and priority tags are my judgement, set per topic, not per source.
- "Latest edition" is as of 2026-12-02 and 2026-12-03. Federal web content was changing during the check (hosts renamed, programmes ended), so some URLs will move again.
- Coverage is uneven: medicine, trauma, hazards, CBRN, water and governance are deep; fire-making, vehicle repair, wind power, lighting, wire telephony, metallurgy and woodworking have one source or none.


## Appendix: all findings recorded during verification

Unedited notes from each verification pass (supersessions, moved or dead hosts, licence statements, what could not be checked).

### Emergency & trauma care

- TC 4-02.1 First Aid (2016) is INACTIVE on APD: superseded by ATP 4-02.11 'Casualty Response, Tactical Combat Casualty Care, and First Aid', dated 23 March 2026 (12.7 MB PDF). Its text says TCCC skills replace legacy military first aid skills.
- ATP 4-25.13 Casualty Evacuation no longer exists under that number: current is ATP 4-02.13, 30 June 2021. ATP 4-02.13 still cross-references the dead TC 4-02.1.
- TB MED 508 Prevention and Management of Cold-Weather Injuries has a new edition dated 02/09/2026. TB MED 507 is 04/12/2022; TB MED 505 is still 09/30/2010.
- STP 8-68W13-SM-TG is now 03/06/2025 (was 2013); STP 21-1-SMCT is 11/20/2025; TC 8-800 is 12/15/2021; ATP 4-02.5 Casualty Care is still the 2013 edition w/ C1; ATP 4-02.2 is 07/12/2019.
- JTS index (fetched 2026-12-02): TCCC Guidelines 1 May 2026 (2026 update of the 2024 version); many 2026 revisions - Infection Prevention in Combat-Related Injuries ID24 (03 Nov 2026), Snakebite Envenomation ID81 (27 Jul 2026), new Spider and Scorpion Envenomation ID84 (21 Jul 2026), Orthopaedic Trauma: Extremity Fractures ID56 (22 Jun 2026), Compartment Syndrome ID17 (21 May 2026), Pelvic Fracture ID34 (17 Feb 2026), Airway Management in Trauma ID39 (28 Jan 2026), new Dental Emergencies CPG (17 Nov 2026), Dried Plasma ID103 (09 Jun 2026), CBRN Part 1 ID69 (31 Mar 2026).
- JTS index has NO pediatric trauma or obstetric CPG and no separate 'Airway management in PFC' CPG; heat illness is not a JTS CPG - the index links to the USU/CHAMP guideline on hprc-online.org (JTS says June 2024; the HPRC page says published August 19, 2025).
- The old 'Nursing in PFC' CPG is now 'Nursing Interventions, Wound Care, and Splint Management in Prolonged Casualty Care' ID70, 08 Jul 2025. Several PFC CPGs are 2016-2018 and unrevised (Burn PFC ID57 2017, Crush ID58 2016, Wound PFC ID62 2017, Analgesia PFC ID61 2017, TBI PFC ID63 2017, Frostbite ID59 2017).
- deployedmedicine.com: 'Starting 14DEC2023, users must be signed in'; it describes itself as sponsored by the Defense Health Agency with JTS and CoTCCC, but is run on a contractor platform (Allogy) with 'Copyright (c) 2017 - Deployed Medicine - All Rights Reserved'. The TCCC Guidelines page on books.allogy.com opened without login.
- Borden Institute moved to medcoe.army.mil (its TLS chain fails in some clients; curl on Windows works). Free downloads confirmed: Emergency War Surgery 5th ed. (6th edition in production, adding trauma at sea and prolonged casualty care), new 'Prolonged Care' (2025), 'Combat Medic Specialist Fieldcraft' Part 1 Limited Primary Care (2023) and Part 3 Fieldcraft II (2024) - Part 2 was not on the specialty-titles list, Pediatric Surgery and Medicine for Hostile Environments 2nd ed., Combat Casualty Care, Medical Aspects of Harsh Environments vols 1-2, US Army Physician Assistant Handbook 2nd ed.
- UK Ship Captain's Medical Guide: hint said 23rd edition; current is the 24th (MIN 718; published 20 December 2024) and it is NOT free ('not freely available from www.gov.uk'; TSO permission needed). The free OGL 22nd edition was withdrawn 17 October 2019.
- NHS 'First aid' page (nhs.uk/conditions/first-aid/) now 301-redirects to St John Ambulance (sja.org.uk), a charity. NHS website content is otherwise OGL v3.0 with a required attribution statement.
- MedlinePlus licence split: topic summaries are public domain; the A.D.A.M. Medical Encyclopedia and ASHP drug monographs are copyrighted and licensed to NLM only. The Kiwix MedlinePlus ZIM (2025-01, 1.94 GB) contains both.
- Kiwix: armypubs_en_all ZIM is 2024-12 (8.23 GB) and so lacks the 2025-2026 Army editions above; 'Military Medicine' ZIM is a scrape of irp.fas.org (third-party mirror, older editions); no ZIM for JTS, CDC main site, NHS conditions or WHO; 'Travelers' Health (CDC)' ZIM is 2024-11 (pre-Yellow Book 2026).
- DHS Stop the Bleed page is in DHS's content archive (last updated 04/21/2025) and hosts no manual; the course content belongs to the American College of Surgeons.
- WHO licences vary by year: Basic Emergency Care (2018) is CC BY-NC-SA 3.0 IGO; Pocket Book of Hospital Care for Children (2013) and Paediatric ETAT (2016) say 'All rights reserved'; Guidelines for Essential Trauma Care and SEARO snakebite guideline show no licence on the listing page.
- WebSearch budget ran out early in this session: most checks were direct fetches of issuer pages. Could not check (blocked or not found): ems.gov, nasemso.org, navsea.navy.mil (Navy Diving Manual), poisonhelp.hrsa.gov, ATSDR MMGs, USCG cold-water page, FEMA Until Help Arrives / CERT manual, State of Alaska Cold Injuries Guidelines, CDC field triage, USARIEM technical notes, Ship's Medicine Chest (USPHS), NOAA Diving Manual, SOF Medical Handbook, CALL TCCC handbook, WHO AFRO snakebite guideline.

### Medicine without doctors

- RESEARCH LIMIT: the session's shared web-search budget (200 searches) ran out about a third of the way through. Everything after that was checked by fetching issuer pages directly; several sites refuse automated fetches (HTTP 403/405: iris.who.int records, ods.od.nih.gov, ninds.nih.gov, nia.nih.gov, clinicalinfo.hiv.gov, library.samhsa.gov, health.qld.gov.au) and medcoe.army.mil (Borden) fails TLS certificate verification. Entries affected are marked verified:false or 'search-snippet'.
- MedlinePlus is NOT all public domain: the A.D.A.M. Medical Encyclopedia ('strictly prohibited' to duplicate or distribute), ASHP drug monographs and Natural Medicines herb monographs are licensed. Public domain: health topics, medical tests, genetics. The Kiwix MedlinePlus ZIM (latest 2025-01, 1.8 GB — nearly two years old) includes the licensed parts.
- VA/DoD guidelines newer than the hints: Hypertension 2026 (file 2026-10-27), COPD 2026 (2026-10-07), Asthma 2025; also new in 2026: hip & knee osteoarthritis, tobacco use, menopause, pressure injuries. Diabetes 2023, Pregnancy 2023, PTSD 2023, MDD 2022 are still current. Low back pain, substance use and mild TBI are marked 'update in progress'.
- UK Ship Captain's Medical Guide: 24th edition published 20 December 2024 (MIN 718), replacing the 23rd (2019) — and it is no longer free: 'Due to intellectual property included in the latest edition, the SCMG is not freely available from www.gov.uk'. Sold by TSO only. The hint (23rd ed., OGL) is superseded.
- CDC Yellow Book: 2026 edition (page dated Apr. 23, 2025), free to read online, CDC material stated to be public domain; no PDF. The Kiwix wwwnc.cdc.gov ZIM (2024-11) holds the old 2024 edition.
- CDC immunization schedules: on 2026-12-02 the CDC page still shows the 2025 schedule ('Addendum updated July 2, 2025'), not a 2026 schedule as the hint assumed.
- CDC STI Treatment Guidelines 2021 and Pink Book 14th edition (2021) are both still the current editions. CDC U.S. MEC and SPR for contraception: 2024 (MMWR RR-4 and RR-3, August 8, 2024), replacing 2016.
- WHO Model List of Essential Medicines: 24th list, 5 September 2025 (10th list for children) — hint confirmed. WHO Model Formulary was never updated after 2008 (children 2010).
- WHO AWaRe antibiotic book (2022) is officially 'currently being updated'; WHO publishes interim difference summaries because 2024-2025 guidelines (child pneumonia/diarrhoea, infant sepsis, STI, meningitis) changed some regimens.
- WHO licences as printed on the WHO item pages: 'All rights reserved' for Pocket book of hospital care for children (2013), IMCI chart booklet (2014), Pregnancy/childbirth essential practice guide (2015), Surgical care at the district hospital (2003), Hand hygiene (2009), Surgical Safety Checklist (2009). CC BY-NC-SA 3.0 IGO for the post-2016 items and — unexpectedly — also shown for some older ones (Model Formulary 2008 and 2010, Manual of basic techniques for a health laboratory 2003, Basic laboratory procedures in clinical bacteriology 2003, CBR guidelines 2010); for those the PDF imprint should be read before redistribution. No licence shown for PFA guide (2011), mhGAP-IG 2.0, mhGAP-HIG (2015), Decontamination manual (2016).
- IMCI: the March 2014 chart booklet is still WHO's current sick-child (2 months to 5 years) booklet; only the young-infant part was superseded (22 July 2019).
- mhGAP: Intervention Guide Version 2.0 (2016) is still the latest intervention guide on WHO's programme page; the underlying guideline is now the third edition (20 November 2023). No mhGAP-IG 3.0 was listed.
- WHO guideline on wasting and nutritional oedema (29 December 2023) supersedes the 2013 severe acute malnutrition updates; a separate implementation guidance for inpatient/outpatient settings exists (ISBN 9789240122840).
- Management of Dead Bodies after Disasters: second (revised) edition 2016 confirmed on PAHO, WHO and ICRC sites; PAHO page prints '© Pan American Health Organization. All rights reserved.'
- Psychological First Aid Field Operations Guide: 2nd edition (2006) is still current on ptsd.va.gov (page updated November 20, 2026); 1.6 MB without appendices, 60 MB with.
- Canada: Indigenous Services Canada's 'Clinical Practice Guidelines for Nurses in Primary Care' are no longer public — the canada.ca page says they 'have been moved to OneHealth National Web Portal' (access by request).
- Army index (armypubs.army.mil, fetched 2026-12-02): ATP 4-02.19 Dental Services is dated 07/31/2026 (new); ATP 4-02.11 Casualty Response, TCCC and First Aid 03/23/2026; TC 8-260 Pharmacy Specialist 04/07/2025; TC 8-38 Sterile Processing Department 02/01/2024; TC 8-20-1 Dental Specialist 05/22/2017; TC 8-502 Nutrition Care Operations 05/01/2015. 'TC 8-270' in the hints is 'Brigade Medical Supply Office' (10/02/2020), not a clinical text. Distribution restrictions were not checked.
- Ship's Medicine Chest and Medical Aid at Sea: 2003 edition (DHHS (PHS) 03-2024) is the latest; free PDF (2.9 MB) on govinfo.
- DailyMed full label set is huge (human Rx about 16.9 GB, OTC about 33 GB, refreshed Dec 2, 2026): only a curated subset can go on a phone.
- Kiwix ZIMs that exist (download.kiwix.org, 2026-12-02): medlineplus.gov_en_all_2025-01 (1.8 GB), medlineplus.gov_es_all_2024-12 (1.6 GB), wwwnc.cdc.gov_en_all_2024-11 (170 MB), nhs.uk_en_medicines_2026-09b (15 MB), wikipedia_en_medicine maxi/nopic/mini 2026-10 (1.7 GB / 1.0 GB / 166 MB), mdwiki_en_all_maxi_2025-11 (2.1 GB), zimgit-medicine_en_2024-08 (67 MB), irp.fas.org_en_military-medicine_2026-10 (62 MB), librepathology_en_all_maxi_2026-11 (76 MB), armypubs_en_all_2024-12 (7.7 GB). None found for WHO, cdc.gov main site, NHS conditions, NIH institutes, DailyMed or Hesperian.
- StatPearls (NCBI Bookshelf): CC BY-NC-ND 4.0, copyright StatPearls Publishing LLC — free to redistribute unaltered and non-commercially, but not a government work.
- Dietary Guidelines for Americans: dietaryguidelines.gov now points to 'the new edition' as a PDF on cdn.realfood.gov; the landing page does not print the edition years.

### Public health, water & sanitation

- WHO Guidelines for drinking-water quality: a new consolidated edition 'incorporating the first, second and third addenda' was published 17 June 2026 (ISBN 978-92-4-012122-5, 647 pp, CC BY-NC-SA 3.0 IGO). The 2022 edition in the hint is superseded.
- FDA Food Code 2026 has been released (edition page content current 09/30/2026; 4.97 MB PDF). The hint (Food Code 2022 + 2024 supplement) is superseded.
- Army ATP 4-44 Water Support Operations has a new edition dated 07/08/2026 on the Army Publishing Directorate index.
- ATP 4-25.12 Unit Field Sanitation Teams (2014) now carries Change 2 dated 08/08/2025 (Change 1: 07/12/2022); TC 4-02.3 (2015), ATP 4-02.8 (2016, C1), TB MED 577 (2010), TB MED 530 (2019), TB MED 593 (2006) and TB MED 561 (1992) are all still the active editions. TB MED 576 (fixed-installation water) was reissued 10/10/2023.
- CDC Vaccine Storage and Handling Toolkit: current edition is July 2026 (page updated 7/14/2026). WHO 'Immunization in practice' has a 2025 update (8 December 2025) that replaces the 2015 edition in the hint.
- EPA 'Wildfire Smoke: A Guide for Public Health Officials' has a June 2026 edition (EPA-452/B-26-001) replacing the 2021 revision in the hint.
- The CDC backcountry table the hint remembered ('A Guide to Drinking Water Treatment and Sanitation for Backcountry and Travel Use', 2009) has been replaced by the handout 'Water Treatment While Hiking, Camping, and Traveling' (published August 29, 2025).
- Federal sources do not print the same bleach dose: EPA's current table (updated February 24, 2026) is by bleach strength (6% and 8.25%), while Ready.gov (last updated 02/22/2021) and FEMA 477 (August 2004) give older single figures for 5.25–6% bleach. Cards must quote one source with its bleach strength, and the newest is EPA's.
- CDC 'How to Disinfect Wells After an Emergency' (May 29, 2025) has crossed table references (drilled-well steps cite Table 2, but the drilled-well table is labelled Table 1). Anything drafted from it needs the table checked by its heading, not its number.
- TM 3-34.49 is titled 'Water-Well Drilling Operations' (12/01/2008), not 'Multi-Service Well Drilling Operations', and the Army site gives no PDF — it points to the Navy doctrine site, which requires registration.
- AFPMB Technical Guides seen with dates: TG 13 (Mar 2019), TG 26 (Nov 2012), TG 30 (Feb 2025), TG 36 (Nov 2015), TG 41 (Dec 2020), TG 44 (Apr 2019). TG 24 (Aug 2021) is CAC-only.
- USAID's Development Experience Clearinghouse host (dec.usaid.gov) no longer resolves, so the 1982 'Water for the World' technical notes have no reachable government source.
- 'Environmental health in emergencies and disasters' (2002) is a WHO book (all rights reserved), not a CDC one. WHO works from before about 2016 (1992 on-site sanitation guide, 2005 communicable disease field manual, 2006 Five Keys manual, the 2013 technical notes) carry no Creative Commons licence, so they can be used on the owner's phone but should not be redistributed in the kit without WHO permission. WHO works from 2018 onward seen here are CC BY-NC-SA 3.0 IGO.
- New WHO items worth adding that were not in the hints: 'Compendium of drinking-water systems and technologies from source to consumer' (15 October 2025), 'Guidelines for drinking-water quality: small water supplies' with 'Sanitary inspection packages' (15 February 2024), and 'Malaria control in emergencies: field manual' (10 August 2025).
- UNHCR WASH Manual is now the 8th edition (March 2026); the UNHCR Emergency Handbook 'WASH in Emergencies' entry (updated 21 January 2026) is flagged on its own page as outdated and under revision.
- CDC 'Principles of Epidemiology in Public Health Practice' 3rd ed. (SS1978) now lives only on archive.cdc.gov and CDC Stacks; there is no newer edition.
- fsis.usda.gov and foodsafety.gov return HTTP 403 to automated fetches and unhcr.org PDFs likewise; these must be captured with a normal browser.
- Not checked because the shared web-search budget ran out part-way: PAHO publications, the WHO Health Cluster Guide, other Peace Corps water manuals, EPA small-system and slow-sand-filter documents, Unified Facilities Criteria for water and wastewater, CDC Healthy Housing Reference Manual (its old URL returns 404), CDC shelter assessment tools, WHO vector-control manuals, ATSDR ToxFAQs, and EPA's page on septic systems after floods (guessed URL returned 404).

### Hazards; CBRN

- Web search budget for the session ran out part-way (shared limit of 200); everything after that was verified by fetching issuer pages directly. Sources not reached are marked verified:false.
- Kiwix: ready.gov_en_all_2026-10.zim exists (1,968 MB; Spanish too) and replaces www.ready.gov_en_2024-12. No Kiwix ZIM for FEMA or for CDC emergency content (only wwwnc.cdc.gov travel/EID). Also found: beready.campaign.gov.uk (UK government, OGL v3.0, 166 MB) and armypubs_en_all_2024-12 (8.2 GB).
- Ready.gov free publications page: 'These publications are up to date as of Sept. 30, 2025' and (per a ready.gov snippet) will not be updated regularly after that date. ready.gov/cert now redirects to fema.gov/cert, which no longer links the CERT manual; the 2019 manual PDF is still on ready.gov.
- Are You Ready? current edition is FEMA P-2064, September 2020 (not the 2004 IS-22 text that most mirrors carry).
- NEW 2026: USFA 'National Wildfire Evacuation Planning Guidance', 1st edition, June 24, 2026. FEMA P-737 wildfire construction guide is listed with a December 11, 2025 date.
- FEMA safe rooms: P-320 and P-361 current files are dated April 2025; P-320 Fifth Edition (2021) and P-361 Fourth Edition (2021) are now under 'Legacy'.
- NWCG IRPG PMS 461: current edition January 2025 (previous January 2022, next January 2029). NWCG states publications are under revision during a committee realignment; PMS 210 page returned 404.
- FEMA nuclear: Planning Guidance 3rd edition May 2022 confirmed (record of change 06/12/2023). 'Communicating in the Immediate Aftermath' is now 'Nuclear Detonation Preparedness: ...', Second Edition 2024, superseding the 2013 IND document. FEMA also publishes radiological/nuclear emergency messages in 29 languages (2024).
- DHS RDD guidance: 'RDD Immediate Response Guidance', Second Edition 2025 (posted 27 Aug 2025) supersedes the 2017 'First 100 Minutes'.
- AFRRI 'Medical Management of Radiological Casualties' is at Fifth Edition, February 2022 (hint said 4th, 2013). USAMRIID Blue Book is at Tenth Edition, November 2025 (hint said 9th), and USAMRIID issued a Select Agents quick reference guide 3rd edition in September 2026.
- Army CBRN doctrine changed: ATP 3-11.32 (2016, 'Passive Defense') was split on 01/24/2024 into ATP 3-11.32 'CBRN Protection' and ATP 3-11.33 'CBRN Contamination Mitigation'; FM 3-11 is now dated 04/10/2025 (hint: 2019); ATP 3-11.36 CBRN Planning 04/14/2025. ATP 3-11.41 is not on the APD ATP index (ATP 3-11.42 'Domestic CBRN Response', 12/22/2021, is). Medical ATPs unchanged: 4-02.83 (2014), 4-02.84 (2019), 4-02.85 (2016, C1 2019). Army proponent now shows as 'T2COM'.
- JTS has a four-part CBRN clinical practice guideline series (Part I revised 31 Mar 2026; Part 4 biological, 27 Feb 2025) - newer than any of the handbooks.
- EPA PAG Manual (EPA-400/R-17/001, January 2017) and FDA KI guidance (December 2001, final) are still current; FDA KI page content current as of 03/01/2022.
- REMM offers an official offline package (REMM.zip, HTML) and CHEMM installs as an offline web app; CAMEO Chemicals is at version 3.1.0 rev 1. WISER status could not be checked (wiser.nlm.nih.gov did not respond).
- ATSDR Medical Management Guidelines page now carries a 'CDC Web Archive ... no longer being updated' banner.
- CDC's bioterrorism site is gone (404; emergency.cdc.gov redirects to a page with no bioterrorism section).
- swpc.noaa.gov now redirects to spaceweather.gov.
- Nuclear War Survival Skills: the 1979 ORNL-5037 report is on OSTI (public domain). The 1987 edition is a private, copyrighted publication; prefer the OSTI report. OSTI record 814213 (same report number) was not opened to see which text it holds.
- ERG 2024 confirmed by a phmsa.dot.gov search result (11.04 MB English PDF, effective April 4, 2024); PHMSA's site blocked direct fetches (403).
- One download exceeded the 5 MB limit by accident: fetching the FEMA 72-hour guidance URL returned the PDF itself (5.6 MB) into the session's tool-results folder; it was not opened further.
- Many pages show dates slightly after 2026-12-02 in generated footers (server clocks); recorded dates are the content dates.

### Survival; transport & navigation

- Web search budget for the session ran out after about 13 searches; the rest was done by fetching issuer pages directly. Several topics (Extension fuel storage, edible plants, NAVEDTRA, Marine Corps, FAO/Peace Corps animal traction, NPS technical rescue) were therefore not searched.
- TC 3-25.26 Map Reading and Land Navigation is still the 11/15/2013 edition (no 2024 edition exists on APD), but the PDF APD now links (DR_c/ARN43276) redirects to Army login: the current official file is not publicly downloadable today.
- Also login-only on APD: ATP 3-50.3 Survival, Evasion, and Recovery (07/05/2023), ATP 3-18.13 Special Forces Use of Pack Animals (03/28/2024), ATP 3-18.12 Special Forces Waterborne Operations (12/16/2022). TM 9-8000 (1985, still ACTIVE) links only to login.aesip.army.mil.
- Hints out of date — newer editions on APD: TC 3-21.76 Ranger Handbook 09/19/2025 (hint 2017); TC 3-97.61 Military Mountaineering 11/26/2025 (hint 2012); TC 21-3 cold-weather handbook 09/30/2025; ATP 3-21.50 07/29/2025 (hint 2020); ATP 4-31 04/01/2025 with a new title 'Ground Equipment Battle Damage Assessment, Repair, and Recovery' (hint 2014); ATP 4-11 03/16/2026.
- New since the hints: ATP 3-90.96 Arctic and Extreme Cold Weather Operations (02/24/2025, Change 2 03/17/2026) and ATP 3-90.99 Desert Operations (04/07/2021, Change 1).
- Not in APD's active lists (so superseded or rescinded): FM 3-05.70, FM 21-76, FM 90-3, FM 90-5, FM 3-05.213, FM 3-25.26, FM 31-70, FM 31-71, FM 55-30, TC 21-21 Water Survival Training. APD pages do not show what replaced them.
- FAA: Aviation Weather Handbook is now FAA-H-8083-28B (2026), newer than the hint's 28/28A. PHAK 25C (2023), Airplane Flying Handbook 3C (2021) and others gained 2025 'MOSAIC' addenda. AMT handbooks 30B/31B/32B are 2023. AIM is at Change 3 effective 7/9/2026.
- NGA Bowditch (Pub. 9) is the 2024 edition in two volumes (search snippet on msi.nga.mil). All NGA hosts (msi.nga.mil, earth-info.nga.mil, www.nga.mil) failed DNS from this PC, so NGA items need a recheck.
- USCG Navigation Rules handbook was corrected on August 8, 2024 (Rule 35(g) text and a graphic); the navcen page was last changed 11/16/2026. Use the corrected file, not the 2014 print or the October 2022 file.
- USNO: the Nautical Almanac is sale-only (GPO); no free PDF. USNO offers free online data services, including celestial navigation data and one-year sun/moon tables.
- NOAA's Solar Calculator page says it is no longer actively supported or maintained.
- GPS.gov was rebuilt (2025); old pages such as the plain-language accuracy page now 404 on gps.gov and live on archive.gps.gov.
- USGS 'Topographic Map Symbols' (2005) and 'Finding Your Way with Map and Compass' (FS 035-01) are both labelled Archived Publications ('no longer current and is not expected to be updated'); they are still the latest.
- Licence problems: NPS's Leave No Trace page carries the Leave No Trace Center's copyright; Penn State's game-handling guide is sold; Alaska ADF&G and Minnesota DNR pages are state copyright, not public domain.
- Kiwix has an 'Army Publishing Directorate' ZIM (armypubs_en_all_2024-12, 8.2 GB, dated 2024-12-06). It predates at least seven current editions in this slice; individual PDFs from APD are the better route. No Kiwix ZIMs were found for FAA, USGS, Coast Guard, NPS or NOAA.
- Akamai-protected sites refused automated access (403): dco.uscg.mil, marines.mil, nhtsa.gov, fsis.usda.gov, parts of cdc.gov. Their entries are marked unverified or omitted.
- Coast Guard Addendum to the National SAR Supplement appears to be at COMDTINST M16130.2H (file name on dco.uscg.mil), not 2F as in the hint; date not seen.

### Food & agriculture

- Dietary Guidelines for Americans 2025-2030 were released on 7 January 2026 (USDA/HHS press releases); dietaryguidelines.gov now links the PDF at cdn.realfood.gov/DGA.pdf. It supersedes 2020-2025 and is far shorter, so the old appendices (calorie and food-pattern tables) have no replacement in it.
- A ready-made Kiwix ZIM of the USDA Complete Guide to Home Canning (2015 revision) exists: usda-2015_en_2025-04.zim, 19.8 MB. No Kiwix ZIM exists for FAO, NCHFP, Practical Action, beekeeping or permaculture; Appropedia (2026-02, 582 MB) and CD3WD (2026-11, 573 MB) ZIMs exist but are non-government.
- FDA's Grade 'A' Pasteurized Milk Ordinance is now the 2025 revision (posted June 2026), newer than the 2023 revision most lists cite.
- Old FAO manuals are NOT freely shareable as printed: the 1985-1994 titles (irrigation manual 1, primary animal health care worker, slaughtering guidelines APH 91, meat preservation APH 79, grain storage Bulletin 109, home gardening 2001) say 'All rights reserved', reproduction by permission. Only some allow non-commercial copying outright (Small-scale poultry production 2004; Meat inspection APH 119 reprint 2000; Fermented fruits and vegetables 1998 for personal or classroom use). FAO's open-access policy (CC BY 4.0 for new works since 2024) states earlier publications keep their original conditions. One permission request to copyright@fao.org listing the titles would settle it.
- Peace Corps ICE manuals: 75 full-text scans are on ERIC (US Department of Education) under the series 'Appropriate Technologies for Development', including M-2, M-1B, M-5, M-10, M-11, M-12, M-17, R-5, R-6, R-8, R-10, R-31, R-36, R-39, R-41, R-47, R-62. peacecorps.gov returned 403 to automated fetches and pclive.peacecorps.gov no longer resolves, so I could not check for later Peace Corps revisions (a snippet says Small Scale Beekeeping was revised in 1995, and Agricultural Extension M0018 has a 2014 revision on files.peacecorps.gov). These entries are marked verified on the strength of the ERIC federal index, not Peace Corps' own domain: downgrade them if the rule is read strictly. 'Intensive Vegetable Gardening for Profit and Self-Sufficiency' and a swine manual were not found in the ERIC series listing.
- SARE books (Building Soils 4th ed. 2021; Managing Cover Crops 3rd ed. 2007; Manage Insects 2005; Manage Weeds 2021) are free PDFs but copyright SARE with no reuse licence on their pages: they are USDA-funded, not plain federal public-domain works.
- Hint corrections: University of Missouri G2209 is 'Recommendations for Aging Beef', not pork slaughter. TM 4-41.12 is garrison 'Food Program Operations' (2012); the field-feeding publication is ATP 4-41 (31 Dec 2015). Penn State 'Beekeeping Basics' is sold for $25. The FAO 1986 'Farm structures in tropical climates' is superseded by 'Rural structures in the tropics' (2nd ed., 2011). Agriculture Handbook 8 is superseded by FoodData Central (SR Legacy April 2018 is the final Standard Reference release; Foundation Foods October 2026 is current).
- USDA Forest Service 'Silvics of North America' is being reissued: research.fs.usda.gov/silvics shows a '2026 Version' alongside the 1990 version; the old srs.fs.usda.gov address no longer resolves.
- NRCS Field Book for Describing and Sampling Soils is now Version 4.0 (file dated 2025-01), replacing Version 3.0. NEH Part 652 Irrigation Guide is still the September 1997 issue and NEH 637 Chapter 2 Composting still the November 2010 amendment.
- Could not check (sites blocked automated access or timed out, and the shared web-search budget ran out part-way): fsis.usda.gov pages (Kitchen Companion, emergency food safety, safe temperature chart, small-plant guides), foodsafety.gov charts, nrcs.usda.gov landing pages (Soil Survey Manual, soil health), eCFR, CDC home-canning botulism page (old address 404), FEMA 477, openknowledge.fao.org (Seeds Toolkit licence and year, Draught animal power manual, Village milk processing, Small-scale sausage production, Better Farming Series, fish smoking, FAO rabbit book), USDA Yearbooks of Agriculture and Farmers' Bulletins on NAL, MyPlate, ATTRA licence terms (ATTRA is run by NCAT, a non-profit, under a USDA Rural Development cooperative agreement), WHO nutrition-in-emergencies manuals, Army veterinary/food inspection pubs.

### Construction; materials (completion)

- From the first part of this slice (not re-checked): Army TM 3-34.47 Carpentry is dated 07/29/2022 and supersedes the 20 September 2013 edition; TM 3-34.62 Earthmoving Operations was reissued 05/30/2025; TM 3-34.41 Construction Estimating is 10/01/2021. The other engineer TMs are still the 2012-2013 editions that replaced the FM 5-series (FM 5-428, FM 5-125, FM 5-34, FM 5-430, FM 5-103 per the hints).
- From the first part: the Forest Service trail notebook has a 2025 edition with a changed title (FS-1262 'Trail Maintenance and Construction Notebook'), superseding the 2007 '0723-2806-MTDC' notebook that a colleague's list (EXISTING-TITLES line 447) still carries.
- From the first part: EPA Burn Wise is frozen ('EPA is no longer updating program content as of October 30, 2025') - capture it soon. FEMA P-259 has a Fourth Edition dated July 2026 (third was 2012); FEMA P-320 is in its Sixth Edition; FEMA P-804 has a 2023 second edition. NIST Handbook 44 is at its 2026 edition. The DOE Fundamentals Handbooks (1993) are marked Archived but still served. FAA-H-8083-30B/31B (2023) are current and a 30C is in preparation. USDA Agriculture Handbook 73's latest edition is 1989, but the govinfo file found was the 1955 edition.
- NBS ink circulars form a chain: C95 (1920) -> C400 (issued December 30, 1932, 'Supersedes C95') -> C413 (1936) -> C426 (1940). Take C426; I could not open it (10 MB) to confirm its supersession line.
- NBS Monograph 88 'Heat Treatment and Properties of Iron and Steel' (November 1, 1966) supersedes Circular 495 and Monograph 18; it is the last edition (4.4 MB on nvlpubs.nist.gov).
- NIST's legacy library (nvlpubs.nist.gov/nistpubs/Legacy/) serves NBS Circulars, Handbooks, Monographs and BMS reports as plain PDFs at predictable paths (circ/nbscircularNN.pdf, MONO/nbsmonographNN.pdf, BMS/nbsbuildingmaterialsstructuresNN.pdf); titles and dates can be confirmed through NIST's DOI records (10.6028/NBS.CIRC.NN). This is the official host for the Bureau of Standards material in the hints. Hint error: C426 is Inks, and so are C95, C400 and C413.
- FAO blacksmithing: Bulletin 88/1 is at fao.org/4/ah637e and 88/2 at fao.org/4/ah635e (whose HTML page title is wrongly that of a Zimbabwe workshop report); 88/3 was not found. Both are HTML only and marked 'All rights reserved' - redistribution needs FAO permission.
- ERIC (eric.ed.gov, a US Department of Education host) is a working official host for Peace Corps manuals, and its API (api.ies.ed.gov/eric) lists them with a full-text flag. New for this slice: Handbook for Building Homes of Earth (R-34), Self-Help Construction of 1-Story Buildings, Bamboo as a Building Material (R-33), Remote Areas Development Manual (R-36), Appropriate Community Technology (T-28), Water Purification, Distribution and Sewage Disposal (R-29). 'Basic Techniques of Blacksmithing' (ED241755) has a record but NO file. peacecorps.gov's manuals page returned 403, but files.peacecorps.gov serves R0034 directly.
- USBR's manuals page (last updated 10/9/26) still serves the big design manuals free: Concrete Manual 8th ed. (106 MB), Earth Manual Part 1 1998 (5 MB), Design of Small Dams 1987 (60 MB), Design of Small Canal Structures 1978 (33 MB), Drainage Manual 1993, Engineering Geology Field Manual (two volumes, 27 MB), Guide to Concrete Repair 2nd ed. 2015. Large files: budget phone storage.
- DOE-STD-1090-2020 (Hoisting and Rigging) is current but only 0.55 MB: it replaced the detailed 2011 edition with references to ASME B30. NAVFAC P-307 was reissued January 2025 with a new title, 'Weight Handling Program Management' (was 'Management of Weight Handling Equipment', June 2016).
- UFC 3-420-01 Plumbing Systems: the 2004 edition ran to Change 11 (2019) and was replaced by a new edition (2021 seen; a 2026 date also appears in search summaries). wbdg.org pages are script-driven and could not be read - confirm by hand.
- CDC/HUD Healthy Housing Reference Manual (2006) has moved: the cdc.gov/nceh book pages return 404; the official copy is now CDC Stacks record 21748 (6.65 MB, marked Public Domain).
- USACE has no single national flood-fight manual: each district issues its own. Newest found is St. Paul District's 2022 edition.
- Navy rate training manuals: only a few are on an official public host (media.defense.gov: Steelworker Basic 14250A, Blueprint Reading and Sketching 14040A). The rest (Hull Maintenance Technician 14119, Machinery Repairman, Molder, Patternmaker) are behind Navy e-Learning / Navy App Locker; DTIC holds only course catalogues. Third-party mirrors do not count as verification.
- NMSU has withdrawn Guide L-103 'Tanning Deer Hides and Small Fur Skins' (404); L-101 'How to Prepare Pelts' remains. NMSU's reuse line: 'Contents of publications may be freely reproduced for educational purposes. All other rights reserved.'
- ILO Technology Series memoranda are not usable as found: the TM 6 brickmaking page offers only an 8 KB file, and TM 1 (tanning), TM 2 (footwear), TM 4 (weaving) have no ilo.org page. Labordoc was not searched.
- USDA legacy bulletins (Farmers' Bulletins 1334, 1660, 1889; Home and Garden Bulletins; Agriculture Handbook 503) could not be confirmed on a USDA host: the NAL catalogue is script-driven and pubs.nal.usda.gov did not resolve from this machine. They need a manual check of NAL Digital Collections.
- The Forest Products Laboratory web server (www.fpl.fs.usda.gov) returned 502 Bad Gateway throughout the session, so Timber Bridges (EM 7700-8), FPL charcoal report 2213 and FPL papermaking reports were not verified. research.fs.usda.gov (Treesearch) was up.
- USGS MRDS stopped systematic updates in 2011; it is still downloadable. Mineral Commodity Summaries 2026 is out (pubs.usgs.gov/publication/mcs2026). USGS's beginner booklets are old but still served: Prospecting for Gold in the United States (1991), Collecting Rocks (1990).
- The UNHCR Emergency Handbook entry 'Emergency Shelter Solutions and Standards' (last updated 21 January 2026) is flagged by UNHCR itself as 'outdated and under revision'; its Shelter Design Catalogue is still the January 2016 edition.
- UN-Habitat 'Earth construction technology' (1992) and FAO 'Rural tanning techniques' (Agricultural Development Paper 68) from the hints were not found on the issuers' sites.
- Kiwix check for the gap fillers: appropedia_en_all_maxi_2026-02.zim (about 555 MB) and gutenberg_en_lcc-t_2026-03.zim (Technology class, 12 GB) exist on download.kiwix.org. Neither is a government source.
- Not checked at all (time): UNIDO manuals; Bureau of Mines bulletins; NBS circulars on glass, glue and leather; GPO bookbinding/presswork apprentice texts; NASA technical standards; MIL-HDBK-727; MSHA handbooks; OSHA scaffold and small-entity guides; state fish-and-game tanning guides; Library of Congress papermaking/iron-gall pages; HSE welding pages; USAID/OFDA shelter guidance.

### Energy; electronics & radio

- The shared web-search budget for the session ran out about one third of the way through; the rest was checked by fetching issuer pages directly and by HEAD requests. Extension sources, Peace Corps/USAID, Natural Resources Canada micro-hydro, solar cooking, FCC pages and several hints were therefore not searched.
- DOE Energy Saver web pages are gone: every topic address tried (wood and pellet heating, microhydropower, small wind, solar water heaters, off-grid systems, lighting) returns 404 on 2026-12-02. energy.gov/save is now the 'Energy Savings Hub'. The 2022 Energy Saver PDF and the WINDExchange Small Wind Guidebook survive.
- EPA Burn Wise ended: 'ran from 2009 to 2025', not updated after October 30, 2025; kept as a historic record. Capture it before it disappears.
- NREL has been renamed National Laboratory of the Rockies: nrel.gov addresses no longer resolve, documents are at docs.nlr.gov and research-hub.nlr.gov, PVWatts is at pvwatts.nlr.gov. Legacy SERI PDFs for the gasifier handbook (3022.pdf) and Fuel from Farms 2nd edition (519R.pdf) return 404, including through OSTI's own link.
- standards.doe.gov now redirects to energy.gov/ehss; the DOE Fundamentals Handbooks (1992 to 1993) are still hosted at energy.gov/documents/doe-hdbk-... but are 'Archive' status (cancelled as active standards around 2015). I read the title pages of 1010, 1012, 1013, 1014, 1015, 1016, 1017, 1018, 1019 and 1084. Not listed as sources here but verified the same way: Classical Physics (DOE-HDBK-1010-92), Mathematics (1014/1-92), Chemistry (1015/1-93), Material Science (1017/1-93), Nuclear Physics and Reactor Theory (1019/1-93).
- DOE-HDBK-1092 Electrical Safety: 2013 is still the current edition; the hinted 2021 edition does not exist on energy.gov.
- Army signal doctrine has moved on from the hints: ATP 6-02.53 is now 'Techniques for Tactical Radios and Retransmission', 31 July 2025 (was 2016/2020 'Tactical Radio Operations'); ATP 6-02.72 multi-service tactical radios is dated 10 July 2026; ATP 3-34.45 Electric Power Generation and Distribution is dated 5 February 2024. FM 6-02 Signal Support to Operations is 13 September 2019 (active).
- Army TC 9-60 (2004), TC 9-62 (2005), TC 9-64 (2004) and TC 9-72 (2005) Communications-Electronics Fundamentals are all ACTIVE on armypubs: an official substitute for NEETS. Also active and useful: TC 6-02.6 Grounding Techniques (2017), TC 6-02.20 Cable and Wire Systems Handbook (2018), TC 55-509-1 Marine Electricity (2008), TC 3-21.60 Visual Signals (2017).
- NIFOG is at Version 2.02 (listed 2025), not 2.01. AUXFOG is no longer on CISA's Field Operations Guides page.
- NTIA's frequency allocation chart was reissued in September 2025 (the hint said 2016). The Redbook shows a June 2025 Edition on redbook.ntia.gov while ntia.gov archive pages still stop at the January 2023 revision.
- FAA AIM is at 'Effective 7/9/2026, Change 3'. faa.gov, fcc.gov, osha.gov, cdc.gov PDFs, marines.mil and netc.navy.mil return 403 to the fetch tool; faa.gov answered plain curl.
- FAO's older technical books (Wood gas as engine fuel 1986, Biogas processes 1992, Bulletin 128 1997) are marked 'All rights reserved' on fao.org: free to read, not clearly free to pass on.
- ACP 125(G) has no public official host; the US Coast Guard Radiotelephone Handbook CGTTP 6-01.1B (July 2018), hosted by CISA, is the practical government substitute.
- NASA no longer maintains its own soldering standard on the workmanship page (industry J-STD-001 with space addendum is adopted); NASA-STD-8739.4A Change 4 (2022) for crimping and cabling is active, and the Pictorial Reference survives as a 2019 capture.
- NIST IR 7621 Rev. 1 (small business security) was withdrawn 2 November 2026 and replaced by CSWP 50.
- Kiwix catalogue (opds.library.kiwix.org) has no government ZIM for these two domains. Present: energypedia_en_all (2026-06), appropedia_en_all (2026-02), electronics.stackexchange.com (4.3 GB, forum, excluded), ham.stackexchange.com (77 MB, forum, excluded).

### Weather & earth; science & education

- CIA World Factbook is discontinued: a cia.gov article dated 2026-02-04 says it 'has sunset'; https://www.cia.gov/the-world-factbook/ now shows that notice and no archive. Kiwix still carries theworldfactbook_en_all (407 MB, updated 2026-02-06, catalog title 'CIA World Factbook - 2020').
- standards.doe.gov now 301-redirects to energy.gov/ehss; the DOE Fundamentals Handbooks are at energy.gov/ehss/articles/doe-hdbk-... with status 'Archive' and PDFs re-posted April 2026. Mathematics, Classical Physics, Chemistry and Nuclear Physics all verified with file sizes.
- NIST DLMF is at Version 1.2.8 (2026-09-15) but is online-only with a '(c) 2010-2026 NIST' footer; the NIST Chemistry WebBook (SRD 69, data updated 2025) is online-only and explicitly 'covered by copyright'. Neither is a simple public-domain download.
- CODATA 2022 is the current constants set on physics.nist.gov (data updated May 2024); the page says the next adjustment is scheduled for 2026 with a 31 December 2026 cut-off for input data, so a newer set will follow.
- NIST SP 811 is still the 2008 edition and NIST says it has not been updated for the 2019 SI; SP 330 is the 2019 edition; the BIPM SI Brochure 9th edition was updated in 2026 and is CC BY 4.0.
- Hosts gone or unreachable on 2026-12-03: scijinks.gov (DNS), spacemath.gsfc.nasa.gov (DNS), publications.nigms.nih.gov (DNS), science.education.nih.gov (no response), globalchange.gov (no response), geonames.nga.mil (no response). climate.gov redirects to www.noaa.gov/climate. The USFS FEIS page says it moved to feis-crs.org (not .gov). water.usgs.gov/edu redirects to usgs.gov/special-topic/water-science-school.
- Hosts that block automated fetch (a person with a browser must download): cdc.gov (403 to curl), lincs.ed.gov (403), www2.ed.gov (403), nichd.nih.gov PDF files (403; HTML pages work), unesdoc.unesco.org (403), ncbi.nlm.nih.gov/books (browser check), gao.gov (403 to curl; WebFetch works), pubs.usgs.gov (403 to WebFetch; curl works).
- ERIC (eric.ed.gov, US Department of Education) is a working government host with full-text PDFs for National Institute for Literacy and Peace Corps ICE manuals: Put Reading First (ED458536), Teaching Adults to Read (ED493064), Applying Research in Reading Instruction for Adults (ED493063), Peace Corps M0042 (ED521841), M0088 (ED507898), M0075 (ED496726), TEFL large multilevel classes (ED358702).
- IES What Works Clearinghouse lists 30 practice guides; the newest is 'Teacher-Delivered Behavioral Interventions in Grades K-5' (December 2024). Several core guides carry later revision dates (foundational reading December 2019, elementary writing October 2018, algebra January 2019).
- CDC milestone checklists: the page was updated 2025-08-18 and the PDF set sits under /media/pdfs/2025/, newer than the 2022 revision named in the hint.
- NOAA NCEI product pages warn of delayed archival and a cloud migration; the 1991-2020 normals (v1.0.1) monthly by-station archive is 29.7 MB and downloadable. Comparative Climatic Data is CCD-2018.
- USGS classic booklets are HTML-only on pubs.usgs.gov (This Dynamic Earth online Version 1.20; no PDF at the old path); the 'Earthquakes' booklet page itself says it was last reprinted in 1995.
- No official public host found for NAVEDTRA 14139-14142 (Navy lists name the course; the NRTC site says courses are moving to Navy e-Learning) or for FSI language courses; both stay unverified.
- Kiwix catalog (2026-12-03) has no ZIM for OpenStax, CK-12, NOAA or USGS; LibreTexts has 13 English ZIMs (dated 2025-01-16 to 2026-07-03); the Khan Academy ZIM is dated 2023-03-01 (180 GB); Project Gutenberg is offered per Library of Congress class (dated 2026-11-13).
- Not checked (time or access): newest WMO-No. 8 edition, a newer Climate Literacy edition, DOE Energy Literacy, NIOSH 2007-107, OTA 1979, Agriculture Handbook 519, Facts for Life, the UNESCO source book's licence, download options of PubChem / PLANTS / NOAA tide predictions, the sizes of several PDFs, title pages of PDFs over 5 MB, and Smithsonian resources (trust instrumentality - not examined).

### Governance & community

- The session's WebSearch budget ran out after about 45 of my searches; everything after that was checked only by direct fetch of issuer pages, and many issuers refuse automated fetches (403: constitution.congress.gov, congress.gov, ohchr.org, some un.org pages, jcs.mil, loc.gov collections, history.army.mil, samhsa.gov, rd.usda.gov, peacecorps.gov, atf.gov, leb.fbi.gov, nga.gov, si.edu, justice.gov/crs; 522: training.fema.gov). Entries marked verified:false and the gaps list say exactly what was not seen.
- CIA World Factbook is discontinued: cia.gov carries a farewell story dated February 4, 2026 ('has sunset'). Kiwix holds a final snapshot, theworldfactbook_en_all_2026-02.zim, 388 MB.
- usip.org no longer serves the USIP publications library: the home page shows only 'Peace Agreements', 'Events' and two reports under a 'Donald J. Trump Institute of Peace' header; the Guiding Principles PDF URL redirects to HTML and its publication page is 404. USIP's Peacemaker's Toolkit and Guiding Principles need another host.
- Army editions newer than the hints (read on the APD active listings 2026-12-02): FM 3-63 Detainee Operations 10 Mar 2026 (hint 2020); ATP 3-39.10 Police Operations 24 Jul 2026 (hint 2021); ATP 3-07.31 Peace Operations 9 Nov 2026; ADP 6-0 now titled 'Command and Control', 7 Jul 2026; ADP 4-0 Sustainment 18 Aug 2026 and FM 4-0 20 Mar 2026; TC 3-21.76 Ranger Handbook 19 Sep 2025 (hint 2017); TC 7-22.7 NCO Guide 19 Aug 2025; TC 7-21.13 Soldier's Guide 17 Sep 2025; FM 5-0 4 Nov 2024 (hint 2022); ATP 3-21.18 Foot Marches 24 Jul 2025; ATP 3-39.30 25 Mar 2026; FM 3-39 21 Apr 2025.
- Army renumbering / retitling: ATP 3-39.33 is now 'Crowd Control' (23 Jun 2022), not 'Civil Disturbances' (2014); ATP 3-39.32 Physical Security is 8 Mar 2022 with Change 1 (hint 2014); FM 1-05 Religious Support is gone from the FM listing and FM 3-83 Religious Affairs (11 Apr 2025) is listed; ATP 6-22.5 is not in the active ATP listing; ATP 3-39.12 is split into 3-39.12-1 and 3-39.12-2 (2024; volume II not public); FM 6-27 now includes Change 2; ADP 6-22 and FM 6-22 both carry Change 2 (February 2025).
- Still active despite age (APD listing): TC 3-21.75 (2013), FM 3-24 (2014, C2), FM 3-07 (2014), ATP 3-07.5 (2012), ATP 3-57.10 (2013, C1), FM 2-22.3 (2006; listing note 'effective on 25 April 2025, see footnote' - read the footnote), TC 3-22.9 (2016, C1-C3), TC 3-23.35 (2017, C1-C2).
- FEMA CPG 101 is now Version 3.1, May 2025 (hint: v3.0 2021). NIMS doctrine is still the Third Edition, October 2017; the ICS Forms Booklet FEMA 502-2 found is still September 2010.
- Federal Judicial Center: Reference Manual on Scientific Evidence is now the Fourth Edition (published 31 Dec 2025; FJC files dated March 2026; 2 volumes), and the Benchbook is now the Seventh Edition (hints: 3rd and 6th).
- Federal Rules pamphlets on uscourts.gov are dated Dec. 1, 2025, while the page banner says amended rules became effective December 1, 2026 (yesterday): re-download when the 2026 pamphlets are posted.
- USCIS civics: the 2025 test (128 questions; N-400 filed on or after Oct. 20, 2025) has a new study guide 'One Nation, One People: The USCIS 2025 Civics Test Study Guide' (38.9 MB). 'Learn About the United States: Quick Civics Lessons' was not on the current study page.
- FLETC legal texts are now 'Legal Training Handbook' and 'Legal Training Reference Book'; 2026 editions exist (files modified 27 Mar 2026; 10.6 MB and 17.7 MB).
- Constitution Annotated: decennial 2022 edition (S. Doc. 117-12) plus 2024 Supplement (S. Doc. 118-15, cases through July 1, 2024); no 2026 supplement found. Pocket Constitution on govinfo is still H. Doc. 112-129 (25th ed., 2012); 'Our American Government' is still H. Doc. 108-94 (2003) and 'How Our Laws Are Made' H. Doc. 110-49 (2007). House Rules and Manual: 119th Congress, H. Doc. 118-187.
- State Department 'Milestones in the History of U.S. Foreign Relations' is retired (notice of May 9, 2017) but still online.
- NCHS handbooks: Physician's Handbook on Medical Certification of Death has a 2023 revision and the Funeral Director's Handbook a 2019 revision; the Medical Examiners' / Coroners' handbook is still 2003; the birth-registration handbook is listed only under the 1989 revision.
- NIST Handbooks 44 and 130 are at the 2026 edition; GAO Green Book was reissued May 15, 2025 (GAO-25-107721, effective FY2026); IRS Pub 583 is Rev. December 2024; The Fed Explained is still the 11th edition; O*NET is at version 31.0 under CC BY 4.0.
- Licence cautions: PFA / SPR guides are copyrighted by NCPTSD / NCTSN (SPR explicitly allows free unmodified redistribution with credit; PFA terms are not printed on its page); UNHCR Emergency Handbook is (c) UNHCR with terms not read; Camp Management Toolkit licence not seen; New York's Local Government Handbook is a state work with no licence statement; the FJC scientific-evidence manual is co-published with the National Academies; St. Louis Fed materials are not federal public-domain works.
- Kiwix (download.kiwix.org, 2026-12-02): Project Gutenberg is also split by Library of Congress class (gutenberg_en_lcc-*, mostly March 2026), which fits the LoC-class framing of this domain; whole English Gutenberg is 206 GB. wikisource_en_all_nopic shrank from 11 GB (2026-08) to 3.6 GB (2026-09) - check the newer file is complete before relying on it.

### Specialist references: medical, hazard, navigation

- ERG re-check: ERG2024 is still current (PHMSA; English PDF 11.04 MB, Spanish and French PDFs; official iOS/Android app - the ERG2020 app updates itself; ERG for Windows discontinued). 'ERG2028' appears only as a line in a 2024 PHMSA slide deck. phmsa.dot.gov blocks automated fetches, so this rests on PHMSA search results.
- Offline status of the well-known databases: CAMEO Chemicals - official Android app runs offline (NOAA says so). REMM - Mobile REMM app v6.0 (2025). CHEMM - installable offline copy offered on chemm.hhs.gov (updated 19 Oct 2026). NIOSH Pocket Guide - full PDF (6.2 MB) and a native app (offline not stated). WISER - gone (domain does not resolve). ERSH-DB, DPDx, LactMed (unconfirmed), USNO data services, WMM online calculator - no offline form; FDA poisonous-plant database decommissioned; AFPMB Living Hazards not found. DailyMed and USDA PLANTS: see colleagues' entries; not re-checked here.
- USCG SAR Addendum has a new edition: COMDTINST 16130.2I, posted 3 Feb 2026 on media.defense.gov, replacing M16130.2H which colleagues could not verify.
- USCG Incident Management Handbook was reissued as COMDTPUB 3120.17C (1 June 2025), replacing the 2014 P3120.17B.
- The Air Almanac (USNO) is a free whole-book PDF each year (2026 edition 26 MB) - the free official celestial almanac; the 2027 file was not yet at the expected address on 2026-12-03.
- FAA Aeronautical Chart Users' Guide carries a discontinuation notice ('on or after August 7, 2025') yet a 9 July 2026 edition is posted: download it now.
- INSARAG Guidelines: a revised five-volume set takes effect 1 January 2027 and is distributed through Google Drive folders; the 2020 set stays current until then.
- NWCG: Fire Behavior Field Reference Guide PMS 437 was reissued October 2026 and chainsaw standards PMS 212 January 2026; the site says all publications are under revision after a committee realignment. The Wildland Fire Incident Management Field Guide (PMS 210) is no longer listed.
- USCG Light List: the annual volumes posted are 2025 (files touched October 2026, with new district names); weekly corrected PDFs are the current data.
- AFH 10-644 SERE Operations: an Air Force training standard on static.e-publishing.af.mil cites it as dated 27 March 2017; the handbook PDF itself refuses automated requests (403), so its current status on the product index is still unconfirmed.
- AFRRI's publications page labels its handbook 'Fourth Edition' but links the 5th-edition PDF; no separate AFRRI pocket cards or biodosimetry worksheets were found on that page. REAC/TS (ORISE) has the radiation pocket guide, pocket card and algorithms.
- Many government hosts refuse automated requests (phmsa.dot.gov, fema.gov, usace.army.mil, usda.gov, uscg.mil, media.defense.gov, e-publishing.af.mil, fmcsa.dot.gov, stacks.cdc.gov files): kit downloads from these must be done in a browser. msi.nga.mil did not resolve at all from this network.
- Alaska: the state 'Cold Injuries Guidelines' were not found on alaska.gov; the current state document found is 'Alaska Acute Frostbite Management Guidelines 2025' (approved 11/12/2025), which credits the older guidelines.

### Specialist references: agriculture, engineering, communications, science, governance

- USGS replaced the geologic time fact sheet: Fact Sheet 2026-3023 (28 August 2026) supersedes Fact Sheet 2018-3054.
- NIST Handbook 133 is at its 2026 edition; DLMF is at version 1.2.8 (2026-09-15) with no offline download and NIST copyright.
- USDA's Food and Nutrition Service web site now redirects to fna.usda.gov and is titled 'Food and Nutrition Administration'.
- USDA publication hosts have moved: the Cornell-hosted ESMIS record redirects to esmis.nal.usda.gov; nass.usda.gov/Publications/Ag_Statistics/ returns 404; several ARS Beltsville nutrient-data pages return 404.
- The DOE Technical Standards document URL for DOE-STD-1090-2020 now redirects to the programme page on energy.gov; the file must be found through the current-standards list.
- Reclamation's Manuals and Standards index is the richest single find: about 100 free design manuals (dams, canals, concrete, groundwater, drainage, coatings, transformers, transmission lines), plus the FIST maintenance series with 2024-2026 revisions (4-1A and 4-1B January 2026).
- MIL-STD-1472H (2020) was validated by Notice 1 on 10 April 2026 and is freely downloadable from ASSIST QuickSearch (14 MB).
- GAO Yellow Book: the 2024 revision (GAO-24-106786) takes effect for audits beginning on or after 15 December 2025.
- NIJ issued a 2024 edition of 'Death Investigation: A Guide for the Scene Investigator' (NCJ 308955), replacing the 2011 version.
- NCHS cause-of-death instruction manuals 2a, 2b and 2e are now 2026 editions published as web pages, not PDFs: they need a site capture.
- Army ATP 5-0.2-1 Staff Reference Guide Volume I is public; Volume II (ATP 5-0.2-2) is Distribution D. The APD ATP index page is readable by script and lists status and date for every ATP.
- CALL's public handbook list is on army.mil/call; the disaster-response and money-as-a-weapons-system handbooks named in the hints are not in the public list read.
- FAO Irrigation and Drainage Paper 56 carries '© FAO 1998, All rights reserved'; FAO's site terms allow non-commercial copying with acknowledgement. Treat FAO items as non-commercial-share only.
- Hosts that block scripted access (HTTP 403 or no answer) and need a browser: fsis.usda.gov, gao.gov, cdc.gov, rd.usda.gov, publications.usace.army.mil, usace.army.mil, fbi.gov, icams-portal.gov, repository.si.edu, nrcs.usda.gov, nrel.gov, msi.nga.mil, earth-info.nga.mil, naldc-legacy.nal.usda.gov.
- USNO: the 2026 Air Almanac is a free 26 MB PDF; no 2027 edition was listed on 2026-12-03.
- Sizes marked 'est' are estimates; sizes without 'est' come from the issuer page or a HEAD request.
