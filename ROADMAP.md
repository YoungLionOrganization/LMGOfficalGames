# LMGOfficalGames · roadmap

## Proposed delivery order

Use the linked checks to identify gaps first. If the current implementation already passes, record the evidence and skip the change. These proposals carry no release commitment.

1. Record each game’s minimum host and RCC contents. [Checks 1.1 and 1.2](ARCHITECTURE.md#L15-L27)
2. Resolve Pocket Factory status and scrolling regressions across viewport sizes. [Checks 2.1 and 2.2](ARCHITECTURE.md#L29-L41)
3. Qualify copied saves before promoting the affected game bundle. [Checks 3.1 and 3.2](ARCHITECTURE.md#L43-L55)

## Verification plan

Baseline `2654e93aa5`. Read the [architecture preamble](ARCHITECTURE.md#system-boundary) and [agent rules](AGENTS.md). These proposed checks track evidence separately from feature delivery. Existing release plans and policies retain their priority.

Start with 1.1. Use its baseline for downstream comparisons. Within each group establish the normal case before the edge case. Record revision, environment, path, input and observed result beside each completed leaf. Keep partial work open and add child IDs without renumbering. Recheck parents after every change.

- [ ] 1.0 Package boundary — [contract](ARCHITECTURE.md#L15-L19)
  - [ ] 1.1 Build one game and compare its resource list to the game tree. [Evidence criteria](ARCHITECTURE.md#L21-L23)
  - [ ] 1.2 Verify a missing entry point prevents a usable bundle from being reported. [Evidence criteria](ARCHITECTURE.md#L25-L27)

- [ ] 2.0 Pocket Factory state — [contract](ARCHITECTURE.md#L29-L33)
  - [ ] 2.1 Advance production and compare the displayed count before and after scrolling. [Evidence criteria](ARCHITECTURE.md#L35-L37)
  - [ ] 2.2 Resize during a long list and check production status stays visible. [Evidence criteria](ARCHITECTURE.md#L39-L41)

- [ ] 3.0 Save compatibility — [contract](ARCHITECTURE.md#L43-L47)
  - [ ] 3.1 Transfer a copied legacy save and compare the restored inventory. [Evidence criteria](ARCHITECTURE.md#L49-L51)
  - [ ] 3.2 Reject a truncated save without overwriting the last usable copy. [Evidence criteria](ARCHITECTURE.md#L53-L55)
