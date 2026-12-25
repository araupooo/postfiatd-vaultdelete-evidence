# Postfiatd VaultDelete evidence pack

VaultDelete transactor rules at a pinned commit: transaction
format (type 67, delegatable, VaultID required) and
single-asset-vault feature gate, no transaction-specific
flags, preflight zero-ID check, preclaim owner and
emptiness checks (assets available, assets total, share
issuance presence, issuer, and outstanding shares), apply
asset-holding removal with no asset-return payment leg,
direct share-issuance destruction, owner share MPToken
removal, pseudo-account and vault object deletion with
owner-count decrements, and result codes.
Evidence: `evidence/2026-12-26-vaultdelete/`
(REPORT.md, INDEX.md, harness/model.py,
scripts/verify-upstream-pin.sh, unedited logs,
MANIFEST.sha256, clean-clone transcript archived in repo;
the clean-clone check also runs in CI). CI: harness,
upstream pin, manifest, tamper detection, clean clone;
separate tamper-abort expected-failure workflow.
`ci-evidence.md` at the repository root archives the
verification evidence for this pack: harness result and
digest, manifest and tamper checks, and clean-clone
evidence.
