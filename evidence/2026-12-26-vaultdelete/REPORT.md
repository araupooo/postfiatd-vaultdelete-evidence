# Postfiatd VaultDelete evidence pack

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. [FAKTA] Every source claim below
was read at that commit in a local checkout and cited by
file and line. [ANALISIS] The harness is a synthetic branch
model of those citations; it does not execute postfiatd or
observe a ledger. [ESTIMASI] No worked numeric example is
needed: every amount test in this transactor is an exact
zero/nonzero comparison, so harness inputs are boundary
values (0, 1, -1), labelled synthetic where they appear.

Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`. VaultDelete.cpp/.h are
transactor-detail files unless pathed.

## A1. Transactor, format, flags, feature gate

[FAKTA] `ttVAULT_DELETE` is transaction type 67,
delegatable, gated on `featureSingleAssetVault`, with
privileges `mustDeleteAcct | destroyMPTIssuance |
mustModifyVault` and the single required field `sfVaultID`
(`include/xrpl/protocol/detail/transactions.macro:886-892`).
The class derives from `Transactor`, uses a `Normal`
consequences factory, and declares only `preflight`,
`preclaim`, and `doApply` (`VaultDelete.h:27-43`): no
`checkExtraFeatures`, `getFlagsMask`, or
`calculateBaseFee` override is declared there.
[FAKTA] `TxFlags.h` defines no VaultDelete-specific flag
or mask; the only vault flags are the VaultCreate flags
`tfVaultPrivate` 0x00010000 and
`tfVaultShareNonTransferable` 0x00020000 with
`tfVaultCreateMask` (`include/xrpl/protocol/TxFlags.h:269-273`).
[ANALISIS] With no specific flags defined for this
transaction, the model treats only the universal flags
(`tfUniversal`, `TxFlags.h:62`) as admissible; a
VaultCreate flag bit on VaultDelete is therefore invalid.
The vault object is `ltVAULT` 0x0084, carrying `sfOwner`,
`sfAccount` (the pseudo-account), `sfAsset`,
`sfAssetsTotal`, `sfAssetsAvailable`, and `sfShareMPTID`
(`include/xrpl/protocol/detail/ledger_entries.macro:494-510`).

## A2. Preflight

[FAKTA] Preflight has exactly one check: a zero
`sfVaultID` returns `temMALFORMED` (-299)
(`VaultDelete.cpp:32-39`;
`include/xrpl/protocol/TER.h:87`). Otherwise it returns
`tesSUCCESS` (0) (`VaultDelete.cpp:41`; `TER.h:244`).
[ANALISIS] Preflight does not check that the vault
exists, who owns it, or whether it is empty; those are
preclaim concerns (A3), so a nonzero ID for a nonexistent
vault passes preflight and fails in preclaim.

## A3. Preclaim

[FAKTA] Preclaim checks, in source order: a missing
vault returns `tecNO_ENTRY` (140)
(`VaultDelete.cpp:47-49`; `TER.h:306`); a sender who is
not the vault owner (`sfOwner` != `sfAccount` of the
transaction) returns `tecNO_PERMISSION` (139)
(`VaultDelete.cpp:51-55`; `TER.h:305`); nonzero
`sfAssetsAvailable` returns `tecHAS_OBLIGATIONS` (151)
(`VaultDelete.cpp:57-61`; `TER.h:317`); nonzero
`sfAssetsTotal` likewise returns `tecHAS_OBLIGATIONS`
(`VaultDelete.cpp:63-67`).
[FAKTA] It then verifies the share issuance can be
destroyed: the MPTokenIssuance named by `sfShareMPTID`
missing returns `tecOBJECT_NOT_FOUND` (160), commented
coverage-excluded (`VaultDelete.cpp:69-80`; `TER.h:326`);
an issuance whose `sfIssuer` is not the vault
pseudo-account returns `tecNO_PERMISSION`, also
coverage-excluded (`VaultDelete.cpp:82-88`); nonzero
`sfOutstandingAmount` (shares still outstanding) returns
`tecHAS_OBLIGATIONS` (`VaultDelete.cpp:90-94`). Success
returns `tesSUCCESS` (`VaultDelete.cpp:96`).
[ANALISIS] All three emptiness tests are `!= 0`, so a
negative available/total/outstanding value (if one could
exist) is rejected exactly like a positive one; the
harness exercises both signs. [ANALISIS] The two
coverage-excluded log messages say "VaultDeposit", not
"VaultDelete" (`VaultDelete.cpp:76,85`) — a copy-paste
artifact in log text only; the result codes are as cited.

## A4. Apply: asset holding and share issuance destruction

[FAKTA] `doApply` re-peeks the vault; missing returns
`tefINTERNAL` as a coverage-excluded impossibility
(`VaultDelete.cpp:99-104`; `TER.h:173`). It destroys the
asset holding first: `removeEmptyHolding` on the vault
pseudo-account for the vault asset, and any non-success
result returns unchanged (`VaultDelete.cpp:106-111`).
[FAKTA] There is no asset-return payment leg in this
function: no send/payment call appears between the
holding removal and the final return
(`VaultDelete.cpp:106-231`). [ANALISIS] That is
consistent with preclaim requiring zero available and
total assets (A3): by apply time there is nothing left
to return, and only the empty holding is removed. The
comment at `VaultDelete.cpp:174` ("Making the payment
and removing the empty holding...") references a payment
this function does not make; it is stale comment text,
not behaviour.
[FAKTA] A missing pseudo-account returns `tefBAD_LEDGER`,
coverage-excluded (`VaultDelete.cpp:113-121`;
`TER.h:170`). The share issuance is destroyed directly,
explicitly not via MPTokenIssuanceDestroy
(`VaultDelete.cpp:123-124`); a missing issuance at this
stage returns `tefINTERNAL`, coverage-excluded
(`VaultDelete.cpp:125-133`). If the vault owner holds an
MPToken for the shares, its empty holding is removed and
failure returns unchanged, coverage-excluded
(`VaultDelete.cpp:135-151`); if none exists the step is
skipped (`VaultDelete.cpp:136`).
[FAKTA] The issuance is removed from the pseudo-account
owner directory — failure returns `tefBAD_LEDGER`,
coverage-excluded (`VaultDelete.cpp:153-160`) — the
pseudo-account owner count is decremented by 1
(`VaultDelete.cpp:161`), and the issuance object is
erased (`VaultDelete.cpp:163`).

## A5. Apply: pseudo-account and vault deletion

[FAKTA] If the pseudo-account owner directory still
exists after issuance erasure, apply returns
`tecHAS_OBLIGATIONS`, coverage-excluded
(`VaultDelete.cpp:165-167`). The pseudo-account object
must exist and its optional `sfVaultID` must equal the
vault key, else `tefBAD_LEDGER`, coverage-excluded
(`VaultDelete.cpp:169-172`). A nonzero pseudo-account
balance, a nonzero pseudo-account owner count, or a
still-existing pseudo-account directory each return
`tecHAS_OBLIGATIONS`, coverage-excluded
(`VaultDelete.cpp:176-195`). The pseudo-account is then
erased (`VaultDelete.cpp:198`).
[FAKTA] The vault is removed from its owner's directory
— failure returns `tefBAD_LEDGER`, coverage-excluded
(`VaultDelete.cpp:200-211`); a missing owner account
returns `tefBAD_LEDGER`, coverage-excluded
(`VaultDelete.cpp:213-220`). The owner count is
decremented by 2, commented as destroying both the vault
and the pseudo-account (`VaultDelete.cpp:222-224`); the
vault object is erased (`VaultDelete.cpp:226-227`);
`associateAsset` is called on the erased vault and asset
(`VaultDelete.cpp:229`); success returns `tesSUCCESS`
(`VaultDelete.cpp:231`).
[ANALISIS] Deletion order is therefore: asset holding,
owner share MPToken (if any), share issuance,
pseudo-account, vault. The two owner-count decrements
are asymmetric by design: -1 to the pseudo-account for
the issuance, -2 to the owner for vault plus
pseudo-account.

## A6. Result codes and negative cases

[FAKTA] Malformed: `temMALFORMED` (zero VaultID) (A2);
feature-off and unknown-specific-flag rejection come
from the format/gate layer (A1). Claimable:
`tecNO_ENTRY`, `tecNO_PERMISSION` (non-owner; wrong
issuance issuer), `tecHAS_OBLIGATIONS` (nonzero
available, total, or outstanding shares),
`tecOBJECT_NOT_FOUND` (missing share issuance) (A3).
Apply: `tefINTERNAL` and `tefBAD_LEDGER`
coverage-excluded impossibilities, `removeEmptyHolding`
passthroughs for the asset holding and owner MPToken,
and `tecHAS_OBLIGATIONS` guards on the pseudo-account
(A4, A5).
[ANALISIS] Negative space: VaultDelete never moves
assets to the owner or anyone else, never checks a
withdrawal policy, freeze, or authorization state, and
never partially deletes — every emptiness condition is
a hard gate in preclaim, and apply only removes empty
holdings and objects. A vault with any assets or any
outstanding shares cannot be deleted by this transaction
at all; emptying it is other transactions' work.

## A7. Limitations

- The harness is a synthetic branch model of the cited
  lines; it does not execute postfiatd, observe a
  ledger, or prove `removeEmptyHolding`, `dirRemove`,
  `adjustOwnerCount`, or `associateAsset` internals.
- The universal-flags-only mask is an inference from the
  absence of a VaultDelete mask in `TxFlags.h` and of a
  `getFlagsMask` override in `VaultDelete.h` (A1); the
  base-class default mask was not traced in this pack.
- Coverage-excluded impossibility branches are modelled
  as written; their unreachability is not proven here.
- Boundary inputs (0, 1, -1) are synthetic; no ledger
  state was observed.
