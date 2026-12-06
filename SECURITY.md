# Security policy

## Reporting a problem

Please report security problems privately, not in a public issue: use GitHub's
[private reporting form](https://github.com/BakerSixCo/Bastion/security/advisories/new). Only the maintainers can see
it. Say what you found, how to reproduce it, and which version or commit you tested.

A dangerous error in a first-aid or survival card is a safety problem, not a security problem: report it with the
[card problem form](https://github.com/BakerSixCo/Bastion/issues/new?template=card-problem.yml) so it is fixed in the
open. It is looked at first.

## What counts

- Any way BASTION connects to the internet, or to anything other than the Meshtastic app on the same phone.
- A way to read BASTION's private data (notes, the casualty log, PINs, approved radios, keys) from another app or
  over a radio.
- A message received over the mesh that makes BASTION act on it as an instruction, or send something the user did not
  approve.
- The wipe PIN leaving private data behind that it should erase.
- Anything that makes BASTION show or send text no one approved.

## Supported versions

BASTION has no release yet. Fixes go into the current development branch.
