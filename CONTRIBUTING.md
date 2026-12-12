# Contributing to BASTION

BASTION is a free, open-source (GPL-3.0) Android app for places with no phone signal. It has official first-aid and
survival guides, an offline library, offline maps, and messaging over Meshtastic radios.

## Ways to help

- **Report bugs.** Try it on an Android phone and [open a bug report](https://github.com/BakerSixCo/Bastion/issues/new/choose).
  Build steps are in the [README](README.md#build-from-source).
- **Report a wrong or outdated guide page** with the same form. Say which page, and what is wrong or newer, with a
  source if you have one.
- **Test messaging.** Meshtastic and radio users can test messages between phones and radios, and tell us what breaks.
- **Suggest sources** for topics the guides do not cover. We can only use government works and material whose licence
  allows offline copies to be kept and shared.
- **Code.** The app is written in Kotlin and Jetpack Compose. Read [CLAUDE.md](CLAUDE.md) first: it holds the
  project's rules.

Issues are public. Leave out anyone's personal or medical details, and your position.

## Ground rules

- BASTION never connects to the internet. Its only local network use is the link to the Meshtastic app on the same
  phone, and it is a documented decision. Pull requests that add other network use, analytics or ads will not be
  merged.
- The app never shows AI-written answers, and nothing AI-written is sent over the radio.
- Be kind and assume good faith.
