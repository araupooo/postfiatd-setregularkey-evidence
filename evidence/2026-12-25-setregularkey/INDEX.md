# Claim index — SetRegularKey

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.
Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`. SetRegularKey.cpp/.h,
Transactor.cpp/.h, SetAccount.cpp, and applySteps.cpp/.h
are transactor-detail files unless pathed.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| ttREGULAR_KEY_SET=5 notDelegatable, empty amendments, sfRegularKey optional (A1) | transactions.macro:129-139; tx_format_type5_not_delegatable_optional_regkey | format | verified |
| No specific flags, universal mask only (A1) | SetRegularKey.h:27-44; Transactor.cpp:302-306; TxFlags.h:59-63; flags_universal_only_mask | temINVALID_FLAG | verified |
| ltACCOUNT_ROOT sfRegularKey optional, flag values (A1) | ledger_entries.macro:148-173; LedgerFormats.h:123-131; sfields.macro:331; account_root_regkey_optional_and_flag_values | object | verified |
| Blocker consequences factory (A1) | SetRegularKey.h:30; applySteps.h:60-68; consequences_blocker | blocker | verified |
| Base fee zero: master signer, password unspent (A1) | SetRegularKey.cpp:28-49; base_fee_password_armed_master_zero | 0 | verified |
| Base fee normal once password spent (A1) | SetRegularKey.cpp:40-48; base_fee_password_spent_normal | base | verified |
| Base fee normal: non-master/unknown key/missing root (A1) | SetRegularKey.cpp:34-48; base_fee_nonmaster_or_unknown_or_missing_normal | base | verified |
| Base fee adds one base per multisig signer (A1) | Transactor.cpp:330-346; base_fee_multisign_signer_count | base*(1+n) | verified |
| Master as regular key, fix on (A2) | SetRegularKey.cpp:51-62; features.macro:113; preflight_master_as_regkey_fix_on_bad_regkey | temBAD_REGKEY | verified |
| Master as regular key, fix off (A2) | SetRegularKey.cpp:54-61; preflight_master_as_regkey_fix_off_ok | tesSUCCESS | verified |
| Regular key absent or other, fix on (A2) | SetRegularKey.cpp:54-61; preflight_regkey_absent_or_other_fix_on_ok | tesSUCCESS | verified |
| Zero source account (A2) | Transactor.cpp:186-191; generic_preflight_zero_account_bad_src | temBAD_SRC_ACCOUNT | verified |
| Non-native/negative/illegal fee (A2) | Transactor.cpp:213-219; generic_preflight_bad_fee | temBAD_FEE | verified |
| Unknown signing key type, preflight (A2) | Transactor.cpp:105-114; generic_preflight_bad_signing_key_tem_bad_signature | temBAD_SIGNATURE | verified |
| Delegate equals account / delegate feature off (A2) | Transactor.cpp:174-181; generic_preflight_delegate_same_account_bad_signer | temBAD_SIGNER/temDISABLED | verified |
| Bad signature, preflight2 (A2) | Transactor.cpp:267-274; generic_preflight2_bad_signature_invalid | temINVALID | verified |
| Preclaim order seq, prior, sign, fee, permission (A3) | applySteps.cpp:196-221; preclaim_order_seq_sign_fee | first failure | verified |
| Missing source account, sequence check (A3) | Transactor.cpp:489-495; preclaim_no_account_ter_no_account | terNO_ACCOUNT | verified |
| Past sequence (A3) | Transactor.cpp:518-522; preclaim_past_seq_tef_past_seq | tefPAST_SEQ | verified |
| Wrong prior / past last ledger / already present (A3) | Transactor.cpp:566-576; preclaim_prior_max_already | tefWRONG_PRIOR/tefMAX_LEDGER/tefALREADY | verified |
| Fee below minimum, open ledger (A3) | Transactor.cpp:399-412; preclaim_fee_insufficient_open_tel_insuf_fee_p | telINSUF_FEE_P | verified |
| Balance below fee, closed ledger (A3) | Transactor.cpp:426-439; preclaim_fee_balance_closed_tec_insuff_fee | tecINSUFF_FEE | verified |
| Balance below fee, open or zero balance (A3) | Transactor.cpp:426-439; preclaim_fee_balance_open_ter_insuf_fee_b | terINSUF_FEE_B | verified |
| Zero fee paid skips balance check (A3) | Transactor.cpp:414-415; preclaim_fee_zero_skips_balance | tesSUCCESS | verified |
| Delegate object missing (A3) | Transactor.cpp:314-328; TER.h:364; preclaim_permission_delegate_missing | tecNO_DELEGATE_PERMISSION | verified |
| No preclaim override, base succeeds (A3) | Transactor.h:232-238; SetRegularKey.h:27-44; preclaim_default_success_no_override | tesSUCCESS | verified |
| Fix on: regular-key signer, master disabled (A4) | Transactor.cpp:842-848; sign_fix_on_regular_key_ok_master_disabled | tesSUCCESS | verified |
| Fix on: master signer enabled (A4) | Transactor.cpp:850-854; sign_fix_on_master_enabled_ok | tesSUCCESS | verified |
| Fix on: master signer disabled (A4) | Transactor.cpp:856-860; sign_fix_on_master_disabled_tef_master_disabled | tefMASTER_DISABLED | verified |
| Fix on: other signer (A4) | Transactor.cpp:862-863; sign_fix_on_other_key_tef_bad_auth | tefBAD_AUTH | verified |
| Fix on: legacy regkey equals account, master disabled (A4) | Transactor.cpp:844-848; sign_fix_on_legacy_regkey_equals_account_ok | tesSUCCESS | verified |
| Fix off: master enabled/disabled (A4) | Transactor.cpp:866-871; sign_fix_off_master_enabled_and_disabled | tesSUCCESS/tefMASTER_DISABLED | verified |
| Fix off: regular-key signer (A4) | Transactor.cpp:872-875; sign_fix_off_regular_key_ok | tesSUCCESS | verified |
| Fix off: other signer, regkey present (A4) | Transactor.cpp:876-881; sign_fix_off_other_with_regkey_tef_bad_auth | tefBAD_AUTH | verified |
| Fix off: other signer, no regkey (A4) | Transactor.cpp:882-888; sign_fix_off_other_no_regkey_tef_bad_auth_master | tefBAD_AUTH_MASTER | verified |
| Unknown signer key type / missing root, checkSign (A4) | Transactor.cpp:759-771; sign_unknown_key_type_tef_bad_auth | tefBAD_AUTH/terNO_ACCOUNT | verified |
| Multi-sign without signer list (A4) | Transactor.cpp:902-910; multi_no_signer_list_tef_not_multi_signing | tefNOT_MULTI_SIGNING | verified |
| Multi-sign quorum not met (A4) | Transactor.cpp:1054-1059; multi_quorum_not_met_tef_bad_quorum | tefBAD_QUORUM | verified |
| Multi-sign quorum met, phantom + master (A4) | Transactor.cpp:1008-1023,1050-1062; multi_quorum_met_phantom_and_master_ok | tesSUCCESS | verified |
| Multi-sign signer not listed / unknown key (A4) | Transactor.cpp:942-971; multi_signer_not_in_list_or_unknown_key_tef_bad_signature | tefBAD_SIGNATURE | verified |
| Multi-sign signer master disabled (A4) | Transactor.cpp:1011-1022; multi_master_disabled_signer_tef_master_disabled | tefMASTER_DISABLED | verified |
| Multi-sign regular-key signer ok/mismatch/absent (A4) | Transactor.cpp:1025-1048; multi_regular_key_signer_ok_and_mismatch | tesSUCCESS/tefBAD_SIGNATURE | verified |
| Set overwrites stored regular key (A5) | SetRegularKey.cpp:74-77,88-91; apply_set_regkey_overwrites | tesSUCCESS | verified |
| Set with master disabled, no signer list (A5) | SetRegularKey.cpp:74-77; apply_set_regkey_master_disabled_no_signers_ok | tesSUCCESS | verified |
| Remove: master enabled, signer list, or already absent (A5) | SetRegularKey.cpp:78-86; apply_remove_regkey_master_enabled_or_signers_ok | tesSUCCESS | verified |
| Remove last alternative, master disabled (A5) | SetRegularKey.cpp:80-83; TER.h:296; apply_remove_regkey_master_disabled_no_signers_no_alternative | tecNO_ALTERNATIVE_KEY | verified |
| Apply with missing account root (A5) | SetRegularKey.cpp:67-69; apply_missing_account_tef_internal | tefINTERNAL | verified |
| lsfPasswordSpent set only at zero minimum fee (A5) | SetRegularKey.cpp:71-72; Transactor.cpp:369-377; apply_password_spent_set_only_zero_minimum_fee | flag | verified |
| Disable master needs regular key or signer list (A5) | SetAccount.cpp:401-417; accountset_disable_master_requires_alternative | tecNO_ALTERNATIVE_KEY | verified |
| Disable master needs master signature; clear re-enables (A5) | SetAccount.cpp:340-351,403-407,420-424; TER.h:308; accountset_disable_master_master_signed_and_clear | tecNEED_MASTER_KEY | verified |
