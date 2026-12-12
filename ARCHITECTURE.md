# LMGOfficalGames · architecture

Inspected [2654e93aa5](https://github.com/YoungLionOrganization/LMGOfficalGames/commit/2654e93aa5d2c61f5532e97e40b8eef9fbb91bfa) on main. Read [agent rules](AGENTS.md) before editing. Use the IDs in the [roadmap](ROADMAP.md#verification-plan) to select the relevant section.

## System boundary

Each game owns a QML tree and game-specific host requirements. A shared builder emits RCC packages. Separate publication tooling handles distribution.

**Local references** — [tools/build_game.py](tools/build_game.py), [tools/test_pocket_factory_runtime.py](tools/test_pocket_factory_runtime.py).

**Verification entry point** — Run the Pocket Factory city and runtime checks for that game. Build the affected RCC and load it in the stated minimum host.

Each section identifies the implementation or distribution surface and the behavior to preserve. The two checks are acceptance criteria. They do not certify the baseline.

## 1. Package boundary

[games](games) · [tools/build_game.py](tools/build_game.py)

The chosen game directory determines which QML and assets belong in its bundle.

### 1.1 Baseline

Build one game and compare its resource list to the game tree.

### 1.2 Boundary case

Verify a missing entry point prevents a usable bundle from being reported.

## 2. Pocket Factory state

[games/pocket_factory_community](games/pocket_factory_community) · [tools/test_pocket_factory_city.mjs](tools/test_pocket_factory_city.mjs)

City progression and visible production status must agree while the player navigates.

### 2.1 Baseline

Advance production and compare the displayed count before and after scrolling.

### 2.2 Boundary case

Resize during a long list and check production status stays visible.

## 3. Save compatibility

[tools/transfer_pocket_factory_save.py](tools/transfer_pocket_factory_save.py) · [tools/test_pocket_factory_runtime.py](tools/test_pocket_factory_runtime.py)

Existing saves cross game revisions independently of catalog publication.

### 3.1 Baseline

Transfer a copied legacy save and compare the restored inventory.

### 3.2 Boundary case

Reject a truncated save without overwriting the last usable copy.
