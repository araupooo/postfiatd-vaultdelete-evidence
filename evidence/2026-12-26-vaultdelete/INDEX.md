# Claim index — VaultDelete

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.
Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`. VaultDelete.cpp/.h are transactor-detail
files unless pathed.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| ttVAULT_DELETE=67 delegatable, VaultID required; ltVAULT (A1) | transactions.macro:886-892; ledger_entries.macro:494; tx_format_type67_delegatable_vaultid_required | format | verified |
| Feature gate off (A1) | transactions.macro:888; feature_single_asset_vault_off_disabled | temDISABLED | verified |
| Feature on, no flags (A1) | transactions.macro:886-892; feature_on_no_flags_ok | tesSUCCESS | verified |
| VaultCreate flag bit invalid (A1) | TxFlags.h:269-273; vaultcreate_flag_bit_invalid_for_vaultdelete | temINVALID_FLAG | verified |
| Universal flags allowed (A1) | TxFlags.h:62; universal_flags_allowed | tesSUCCESS | verified |
| Zero VaultID (A2) | VaultDelete.cpp:35-38; TER.h:87; preflight_zero_vault_id_malformed | temMALFORMED | verified |
| Nonzero VaultID (A2) | VaultDelete.cpp:41; preflight_nonzero_vault_id_ok | tesSUCCESS | verified |
| Preflight ignores existence (A2) | VaultDelete.cpp:32-42,47-49; preflight_only_check_no_existence_or_owner | tesSUCCESS/tecNO_ENTRY | verified |
| Missing vault (A3) | VaultDelete.cpp:47-49; TER.h:306; preclaim_missing_vault_no_entry | tecNO_ENTRY | verified |
| Not owner (A3) | VaultDelete.cpp:51-55; TER.h:305; preclaim_not_owner_no_permission | tecNO_PERMISSION | verified |
| Available >0 (A3) | VaultDelete.cpp:57-61; TER.h:317; preclaim_assets_available_positive_obligations | tecHAS_OBLIGATIONS | verified |
| Available <0 (A3) | VaultDelete.cpp:57-61; preclaim_assets_available_negative_obligations | tecHAS_OBLIGATIONS | verified |
| Total >0 (A3) | VaultDelete.cpp:63-67; preclaim_assets_total_positive_obligations | tecHAS_OBLIGATIONS | verified |
| Total <0 (A3) | VaultDelete.cpp:63-67; preclaim_assets_total_negative_obligations | tecHAS_OBLIGATIONS | verified |
| Missing share issuance (A3) | VaultDelete.cpp:69-80; TER.h:326; preclaim_missing_share_issuance_object_not_found | tecOBJECT_NOT_FOUND | verified |
| Issuer not pseudo-account (A3) | VaultDelete.cpp:82-88; preclaim_issuance_issuer_not_pseudo_no_permission | tecNO_PERMISSION | verified |
| Outstanding >0 (A3) | VaultDelete.cpp:90-94; preclaim_outstanding_shares_positive_obligations | tecHAS_OBLIGATIONS | verified |
| Outstanding <0 (A3) | VaultDelete.cpp:90-94; preclaim_outstanding_shares_negative_obligations | tecHAS_OBLIGATIONS | verified |
| Owner, all zero (A3) | VaultDelete.cpp:96; preclaim_all_zero_owner_ok | tesSUCCESS | verified |
| Order owner before assets (A3) | VaultDelete.cpp:51-61; preclaim_order_owner_before_assets | tecNO_PERMISSION | verified |
| Order available first (A3) | VaultDelete.cpp:57-80; preclaim_order_available_before_total_and_issuance | tecHAS_OBLIGATIONS | verified |
| Order total before issuance (A3) | VaultDelete.cpp:63-80; preclaim_order_total_before_issuance | tecHAS_OBLIGATIONS | verified |
| Order issuance first (A3) | VaultDelete.cpp:69-94; preclaim_order_issuance_before_issuer_and_outstanding | tecOBJECT_NOT_FOUND | verified |
| Order issuer before outstanding (A3) | VaultDelete.cpp:82-94; preclaim_order_issuer_before_outstanding | tecNO_PERMISSION | verified |
| Apply missing vault (A4) | VaultDelete.cpp:102-104; TER.h:173; apply_missing_vault_tef_internal | tefINTERNAL | verified |
| Asset holding remove fails (A4) | VaultDelete.cpp:106-111; apply_asset_holding_remove_failure_passthrough | passthrough | verified |
| Asset holding removed first (A4) | VaultDelete.cpp:106-111; apply_asset_holding_removed_first_effect | first effect | verified |
| Missing pseudo-account (A4) | VaultDelete.cpp:113-121; TER.h:170; apply_missing_pseudo_account_bad_ledger | tefBAD_LEDGER | verified |
| Apply missing issuance (A4) | VaultDelete.cpp:125-133; apply_missing_share_issuance_tef_internal | tefINTERNAL | verified |
| Owner MPToken absent skipped (A4) | VaultDelete.cpp:135-136; apply_owner_mptoken_absent_skipped | skipped | verified |
| Owner MPToken removed (A4) | VaultDelete.cpp:135-151; apply_owner_mptoken_present_removed | removed | verified |
| Owner MPToken remove fails (A4) | VaultDelete.cpp:138-151; apply_owner_mptoken_remove_failure_passthrough | passthrough | verified |
| Issuance dirRemove fails (A4) | VaultDelete.cpp:153-160; apply_issuance_dir_remove_failure_bad_ledger | tefBAD_LEDGER | verified |
| Pseudo owner count -1 (A4) | VaultDelete.cpp:161; apply_pseudo_owner_count_decrement_one | -1 | verified |
| Issuance erased after dirRemove (A4) | VaultDelete.cpp:153-163; apply_issuance_erased_after_dir_remove | order | verified |
| Pseudo dir remains (A5) | VaultDelete.cpp:165-167; apply_pseudo_dir_remains_obligations | tecHAS_OBLIGATIONS | verified |
| Pseudo SLE missing/VaultID mismatch (A5) | VaultDelete.cpp:169-172; apply_pseudo_sle_missing_or_vaultid_mismatch_bad_ledger | tefBAD_LEDGER | verified |
| Pseudo balance nonzero (A5) | VaultDelete.cpp:176-181; apply_pseudo_balance_nonzero_obligations | tecHAS_OBLIGATIONS | verified |
| Pseudo owner count nonzero (A5) | VaultDelete.cpp:183-188; apply_pseudo_owner_count_nonzero_obligations | tecHAS_OBLIGATIONS | verified |
| Pseudo dir exists (A5) | VaultDelete.cpp:190-195; apply_pseudo_dir_exists_obligations | tecHAS_OBLIGATIONS | verified |
| Pseudo erased before vault (A5) | VaultDelete.cpp:198,227; apply_pseudo_account_erased_before_vault | order | verified |
| Vault dirRemove fails (A5) | VaultDelete.cpp:200-211; apply_vault_dir_remove_failure_bad_ledger | tefBAD_LEDGER | verified |
| Missing owner account (A5) | VaultDelete.cpp:213-220; apply_missing_owner_account_bad_ledger | tefBAD_LEDGER | verified |
| Owner count -2 (A5) | VaultDelete.cpp:222-224; apply_owner_count_decrement_two | -2 | verified |
| Vault erased, associateAsset (A5) | VaultDelete.cpp:226-229; apply_vault_erased_then_associate_asset | order | verified |
| Apply success full order (A4-A5) | VaultDelete.cpp:106-231; apply_success_full_effect_order | tesSUCCESS | verified |
| No asset-return payment leg (A4) | VaultDelete.cpp:106-231; apply_no_asset_return_payment_leg | none | verified |
| Order holding before issuance (A4) | VaultDelete.cpp:106-133; apply_order_asset_holding_before_issuance_destroy | passthrough | verified |
| Order issuance before pseudo (A4-A5) | VaultDelete.cpp:153-181; apply_order_issuance_before_pseudo_destroy | tecHAS_OBLIGATIONS | verified |
| Order pseudo checks before vault dirRemove (A5) | VaultDelete.cpp:176-211; apply_order_pseudo_checks_before_vault_dir_remove | tecHAS_OBLIGATIONS | verified |
