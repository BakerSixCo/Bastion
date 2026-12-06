# How to help BASTION

BASTION is a free, open-source (GPL-3.0) Android app for people in the backcountry, where there is no phone signal:
offline maps, an offline library, text messaging over small off-grid radios (Meshtastic), and short first-aid and
survival cards to follow step by step. It is a community project, and most of the help it needs is not code.

## Check the cards (no coding needed)

The field cards are short steps taken from official sources (US Army, CDC, FEMA, WHO and others), with the source
quoted word for word under every step. They are best-effort emergency information, not medical advice, and each one
needs people who do this work for real to check it.

- **Review a batch.** There are three review sites: medical first aid (paramedics, EMTs, nurses, physicians,
  wilderness medicine), survival skills (survival and outdoor instructors, search and rescue) and emergency
  preparedness (emergency management, public health, water quality). One batch is about 6 cards and takes under an
  hour, on a phone or a computer, with no sign-up. Review links are shared by the maintainer: open a
  [Volunteer to review cards](https://github.com/BakerSixCo/Bastion/issues/new?template=volunteer-review.yml) issue and you will get one.
- **Credit is your choice.** After a finished batch you can ask to be listed by name in
  [CONTRIBUTORS.md](CONTRIBUTORS.md). We never say which cards anyone reviewed.

## Report a problem with a card

Use the [Report a problem with a card](https://github.com/BakerSixCo/Bastion/issues/new?template=card-problem.yml) form: which card, which line, what is
wrong, and what it should say. A source (document, edition, page) helps a lot. Reports of a dangerous step are looked
at first, and a card found dangerous is withdrawn until it is fixed.

Cards live in `tools/knowledge/cards/` (one JSON file per card: the steps, warnings and quoted sources). Please report
problems rather than editing card text in a pull request: card text changes only through BASTION's checking process
(every line checked against its source, then independent reviews).

Issues are public. Do not include anyone's personal or medical details.

## Other ways to help

- **Try the app** on an Android phone and [report bugs](https://github.com/BakerSixCo/Bastion/issues/new/choose). Build steps are in the
  [README](README.md#build).
- **Meshtastic and radio users:** test messaging between phones and radios, and tell us what breaks.
- **Suggest sources** for topics we do not cover. We can use government works and material published free to share
  and copy offline.
- **Code:** Kotlin and Jetpack Compose. Read [CLAUDE.md](CLAUDE.md) first: it holds the project's rules.

## Ground rules

- BASTION never connects to the internet. Its few local network uses (such as the link to the Meshtastic app on the
  same phone) are each a documented decision in CLAUDE.md. Pull requests that add other network use, analytics or
  ads will not be merged.
- The phone never shows AI-written answers, and nothing AI-written is sent over the radio.
- Be kind and assume good faith. People here are volunteering their time.
