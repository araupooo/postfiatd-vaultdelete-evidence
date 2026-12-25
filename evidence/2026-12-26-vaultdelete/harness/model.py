#!/usr/bin/env python3
"""Synthetic offline model of VaultDelete branches at pinned postfiatd
0085a1ff885d6a446369cf73a4430f75af22be55. Does not execute postfiatd
and does not observe a ledger. Amounts are plain numbers; helper
results (removeEmptyHolding) are modelled as passthrough strings."""
import hashlib, json, sys
PIN="0085a1ff885d6a446369cf73a4430f75af22be55"
TX_TYPE=67  # transactions.macro:886-892 ttVAULT_DELETE
LT_VAULT=0x0084  # ledger_entries.macro:494
TF_UNIVERSAL=0xC0000000  # TxFlags.h:62 tfFullyCanonicalSig|tfInnerBatchTxn
# No VaultDelete-specific flags or mask in TxFlags.h; the vault flags at
# TxFlags.h:269-273 are VaultCreate-only. Model: universal flags only.
TF_MASK=~TF_UNIVERSAL

def gate(feature=True, flags=0):
    # transactions.macro:886-889 featureSingleAssetVault; VaultDelete.h:27-43
    # declares no checkExtraFeatures/getFlagsMask override.
    if not feature: return "temDISABLED"
    if flags & TF_MASK: return "temINVALID_FLAG"
    return "tesSUCCESS"

def preflight(vault_id=1):
    # VaultDelete.cpp:32-42, the only preflight check
    if vault_id==0: return "temMALFORMED"
    return "tesSUCCESS"

def preclaim(vault=True, owner=True, assets_available=0, assets_total=0,
             issuance=True, issuer_is_pseudo=True, outstanding=0):
    # VaultDelete.cpp:44-97, in source order
    if not vault: return "tecNO_ENTRY"
    if not owner: return "tecNO_PERMISSION"
    if assets_available!=0: return "tecHAS_OBLIGATIONS"
    if assets_total!=0: return "tecHAS_OBLIGATIONS"
    if not issuance: return "tecOBJECT_NOT_FOUND"
    if not issuer_is_pseudo: return "tecNO_PERMISSION"
    if outstanding!=0: return "tecHAS_OBLIGATIONS"
    return "tesSUCCESS"

def apply_flow(vault=True, asset_holding="tesSUCCESS", pseudo=True,
               issuance=True, owner_mptoken=False,
               owner_mptoken_remove="tesSUCCESS",
               issuance_dir_remove=True, pseudo_dir_remains=False,
               pseudo_sle=True, pseudo_vault_id_match=True,
               pseudo_balance=0, pseudo_owner_count=0,
               pseudo_dir_exists=False, vault_dir_remove=True,
               owner_acct=True):
    # VaultDelete.cpp:99-232, in source order. Returns (result, effects).
    fx=[]
    if not vault: return "tefINTERNAL", tuple(fx)
    # Destroy the asset holding (106-111); no payment/return leg exists.
    if asset_holding!="tesSUCCESS": return asset_holding, tuple(fx)
    fx.append("asset_holding_removed")
    if not pseudo: return "tefBAD_LEDGER", tuple(fx)  # 113-120
    # Destroy share issuance directly, no MPTokenIssuanceDestroy (122-163)
    if not issuance: return "tefINTERNAL", tuple(fx)  # 126-132
    if owner_mptoken:  # 135-151
        if owner_mptoken_remove!="tesSUCCESS":
            return owner_mptoken_remove, tuple(fx)
        fx.append("owner_mptoken_removed")
    if not issuance_dir_remove: return "tefBAD_LEDGER", tuple(fx)  # 153-159
    fx.append("issuance_dir_removed")
    fx.append("pseudo_owner_count-1")  # 161
    fx.append("issuance_erased")  # 163
    if pseudo_dir_remains: return "tecHAS_OBLIGATIONS", tuple(fx)  # 166-167
    # Destroy pseudo-account (169-198)
    if not pseudo_sle or not pseudo_vault_id_match:
        return "tefBAD_LEDGER", tuple(fx)  # 170-172
    if pseudo_balance!=0: return "tecHAS_OBLIGATIONS", tuple(fx)  # 176-181
    if pseudo_owner_count!=0: return "tecHAS_OBLIGATIONS", tuple(fx)  # 183-188
    if pseudo_dir_exists: return "tecHAS_OBLIGATIONS", tuple(fx)  # 190-195
    fx.append("pseudo_account_erased")  # 198
    # Remove vault from owner directory, destroy vault (200-231)
    if not vault_dir_remove: return "tefBAD_LEDGER", tuple(fx)  # 202-211
    fx.append("vault_dir_removed")
    if not owner_acct: return "tefBAD_LEDGER", tuple(fx)  # 213-220
    fx.append("owner_count-2")  # 222-224
    fx.append("vault_erased")  # 227
    fx.append("associate_asset")  # 229
    return "tesSUCCESS", tuple(fx)  # 231

CASES=[]
def case(name, got, want): CASES.append((name, got, want))

case("tx_format_type67_delegatable_vaultid_required",
 (TX_TYPE, LT_VAULT), (67, 0x0084))
case("feature_single_asset_vault_off_disabled",
 gate(feature=False), "temDISABLED")
case("feature_on_no_flags_ok", gate(), "tesSUCCESS")
case("vaultcreate_flag_bit_invalid_for_vaultdelete",
 gate(flags=0x00010000), "temINVALID_FLAG")
case("universal_flags_allowed", gate(flags=TF_UNIVERSAL), "tesSUCCESS")
case("preflight_zero_vault_id_malformed", preflight(0), "temMALFORMED")
case("preflight_nonzero_vault_id_ok", preflight(12345), "tesSUCCESS")
case("preflight_only_check_no_existence_or_owner",
 (preflight(999), preclaim(vault=False)), ("tesSUCCESS", "tecNO_ENTRY"))
case("preclaim_missing_vault_no_entry",
 preclaim(vault=False), "tecNO_ENTRY")
case("preclaim_not_owner_no_permission",
 preclaim(owner=False), "tecNO_PERMISSION")
case("preclaim_assets_available_positive_obligations",
 preclaim(assets_available=1), "tecHAS_OBLIGATIONS")
case("preclaim_assets_available_negative_obligations",
 preclaim(assets_available=-1), "tecHAS_OBLIGATIONS")
case("preclaim_assets_total_positive_obligations",
 preclaim(assets_total=1), "tecHAS_OBLIGATIONS")
case("preclaim_assets_total_negative_obligations",
 preclaim(assets_total=-1), "tecHAS_OBLIGATIONS")
case("preclaim_missing_share_issuance_object_not_found",
 preclaim(issuance=False), "tecOBJECT_NOT_FOUND")
case("preclaim_issuance_issuer_not_pseudo_no_permission",
 preclaim(issuer_is_pseudo=False), "tecNO_PERMISSION")
case("preclaim_outstanding_shares_positive_obligations",
 preclaim(outstanding=1), "tecHAS_OBLIGATIONS")
case("preclaim_outstanding_shares_negative_obligations",
 preclaim(outstanding=-1), "tecHAS_OBLIGATIONS")
case("preclaim_all_zero_owner_ok", preclaim(), "tesSUCCESS")
case("preclaim_order_owner_before_assets",
 preclaim(owner=False, assets_available=5), "tecNO_PERMISSION")
case("preclaim_order_available_before_total_and_issuance",
 preclaim(assets_available=5, assets_total=5, issuance=False),
 "tecHAS_OBLIGATIONS")
case("preclaim_order_total_before_issuance",
 preclaim(assets_total=5, issuance=False), "tecHAS_OBLIGATIONS")
case("preclaim_order_issuance_before_issuer_and_outstanding",
 preclaim(issuance=False, issuer_is_pseudo=False, outstanding=5),
 "tecOBJECT_NOT_FOUND")
case("preclaim_order_issuer_before_outstanding",
 preclaim(issuer_is_pseudo=False, outstanding=5), "tecNO_PERMISSION")
case("apply_missing_vault_tef_internal",
 apply_flow(vault=False)[0], "tefINTERNAL")
case("apply_asset_holding_remove_failure_passthrough",
 apply_flow(asset_holding="tecHAS_OBLIGATIONS"),
 ("tecHAS_OBLIGATIONS", ()))
case("apply_asset_holding_removed_first_effect",
 apply_flow()[1][0], "asset_holding_removed")
case("apply_missing_pseudo_account_bad_ledger",
 apply_flow(pseudo=False), ("tefBAD_LEDGER", ("asset_holding_removed",)))
case("apply_missing_share_issuance_tef_internal",
 apply_flow(issuance=False)[0], "tefINTERNAL")
case("apply_owner_mptoken_absent_skipped",
 "owner_mptoken_removed" in apply_flow()[1], False)
case("apply_owner_mptoken_present_removed",
 "owner_mptoken_removed" in apply_flow(owner_mptoken=True)[1], True)
case("apply_owner_mptoken_remove_failure_passthrough",
 apply_flow(owner_mptoken=True, owner_mptoken_remove="tecINTERNAL")[0],
 "tecINTERNAL")
case("apply_issuance_dir_remove_failure_bad_ledger",
 apply_flow(issuance_dir_remove=False)[0], "tefBAD_LEDGER")
case("apply_pseudo_owner_count_decrement_one",
 "pseudo_owner_count-1" in apply_flow()[1], True)
case("apply_issuance_erased_after_dir_remove",
 apply_flow()[1][1:4],
 ("issuance_dir_removed", "pseudo_owner_count-1", "issuance_erased"))
case("apply_pseudo_dir_remains_obligations",
 apply_flow(pseudo_dir_remains=True)[0], "tecHAS_OBLIGATIONS")
case("apply_pseudo_sle_missing_or_vaultid_mismatch_bad_ledger",
 (apply_flow(pseudo_sle=False)[0],
  apply_flow(pseudo_vault_id_match=False)[0]),
 ("tefBAD_LEDGER", "tefBAD_LEDGER"))
case("apply_pseudo_balance_nonzero_obligations",
 apply_flow(pseudo_balance=1)[0], "tecHAS_OBLIGATIONS")
case("apply_pseudo_owner_count_nonzero_obligations",
 apply_flow(pseudo_owner_count=1)[0], "tecHAS_OBLIGATIONS")
case("apply_pseudo_dir_exists_obligations",
 apply_flow(pseudo_dir_exists=True)[0], "tecHAS_OBLIGATIONS")
case("apply_pseudo_account_erased_before_vault",
 apply_flow()[1].index("pseudo_account_erased")
 < apply_flow()[1].index("vault_erased"), True)
case("apply_vault_dir_remove_failure_bad_ledger",
 apply_flow(vault_dir_remove=False)[0], "tefBAD_LEDGER")
case("apply_missing_owner_account_bad_ledger",
 apply_flow(owner_acct=False)[0], "tefBAD_LEDGER")
case("apply_owner_count_decrement_two",
 "owner_count-2" in apply_flow()[1], True)
case("apply_vault_erased_then_associate_asset",
 apply_flow()[1][-2:], ("vault_erased", "associate_asset"))
case("apply_success_full_effect_order",
 apply_flow(),
 ("tesSUCCESS",
  ("asset_holding_removed", "issuance_dir_removed",
   "pseudo_owner_count-1", "issuance_erased", "pseudo_account_erased",
   "vault_dir_removed", "owner_count-2", "vault_erased",
   "associate_asset")))
case("apply_no_asset_return_payment_leg",
 any("pay" in e or "return" in e or "send" in e
     for e in apply_flow()[1]), False)
case("apply_order_asset_holding_before_issuance_destroy",
 apply_flow(asset_holding="tecINTERNAL", issuance=False)[0],
 "tecINTERNAL")
case("apply_order_issuance_before_pseudo_destroy",
 apply_flow(pseudo_dir_remains=True, pseudo_balance=5)[0],
 "tecHAS_OBLIGATIONS")
case("apply_order_pseudo_checks_before_vault_dir_remove",
 apply_flow(pseudo_balance=5, vault_dir_remove=False),
 ("tecHAS_OBLIGATIONS",
  ("asset_holding_removed", "issuance_dir_removed",
   "pseudo_owner_count-1", "issuance_erased")))

def main():
    results=[{"case":n,"detail":"ok" if g==w else f"got {g!r} want {w!r}",
              "pass":g==w} for n,g,w in CASES]
    passed=sum(r["pass"] for r in results)
    digest=hashlib.sha256(json.dumps(results,sort_keys=True,
        separators=(",",":")).encode()).hexdigest()
    out={"pin":PIN,"passed":passed,"total":len(results),
         "overall_pass":passed==len(results),"digest":digest,"cases":results}
    json.dump(out,sys.stdout,indent=2,sort_keys=True); print()
    print(f"HARNESS {'PASS' if out['overall_pass'] else 'FAIL'}: "
          f"{passed}/{len(results)} cases passed",file=sys.stderr)
    print(f"digest: {digest}",file=sys.stderr)
    return 0 if out["overall_pass"] else 1
if __name__=="__main__": sys.exit(main())
