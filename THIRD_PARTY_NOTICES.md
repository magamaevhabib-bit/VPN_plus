# Third-party notices

`backend/vpnplus/stars.py` adapts invoice construction from Remnashop v0.8.2,
commit `06350c6cb3e1f13b4da316852f102bee6bf26949`.

Copyright (c) 2024 snoups. MIT License. The complete notice is preserved in
[third_party/remnashop/LICENSE](third_party/remnashop/LICENSE).

Source, version and adaptation scope: [IMPORT.json](third_party/remnashop/IMPORT.json).
The full Remnashop runtime, scheduler and billing handlers are not imported.

Remnawave and Xray are selected upstream container components. No source files
from those projects are copied into our adapter. Remnawave is AGPL-3.0-only
according to its package metadata; its LICENSE header and network-source
obligations are documented in [the component review](docs/COMPONENTS_RESEARCH.md).
Xray is MPL-2.0. Distribution, notices and dependencies of the final images must
be checked for the release actually shipped.
