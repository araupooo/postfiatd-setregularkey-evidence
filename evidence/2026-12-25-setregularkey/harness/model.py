#!/usr/bin/env python3
"""Synthetic offline model of SetRegularKey branches at pinned postfiatd
0085a1ff885d6a446369cf73a4430f75af22be55. Does not execute postfiatd
and does not observe a ledger. Branch inputs (signer identity, flag
state, fee amounts) are supplied directly; signature verification,
public-key hashing, and load-based fee scaling are not computed."""
import hashlib, json, sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"
# transactions.macro:133-139; ledger_entries.macro:148-173
TX_TYPE = 5
DELEGATABLE = False
MACRO_AMENDMENTS = None  # uint256{}: no feature named
TX_FIELDS = {"sfRegularKey": "soeOPTIONAL"}
LT_ACCOUNT_ROOT = 0x0061
ACCOUNT_ROOT_FIELDS = {
    "sfAccount": "soeREQUIRED", "sfSequence": "soeREQUIRED",
    "sfBalance": "soeREQUIRED", "sfOwnerCount": "soeREQUIRED",
    "sfPreviousTxnID": "soeREQUIRED",
    "sfPreviousTxnLgrSeq": "soeREQUIRED",
    "sfRegularKey": "soeOPTIONAL",
}
# TxFlags.h:60-63; LedgerFormats.h:125,131; sfields.macro:331
TF_FULLY_CANONICAL_SIG = 0x80000000
TF_INNER_BATCH_TXN = 0x40000000
TF_UNIVERSAL = TF_FULLY_CANONICAL_SIG | TF_INNER_BATCH_TXN
TF_UNIVERSAL_MASK = ~TF_UNIVERSAL & 0xFFFFFFFF
LSF_PASSWORD_SPENT = 0x00010000
LSF_DISABLE_MASTER = 0x00100000
SF_REGULAR_KEY_FIELD = ("ACCOUNT", 8)
CONSEQUENCES = "Blocker"  # SetRegularKey.h:30

def flags_ok(flags):
    # Transactor.cpp:87-93 with base mask Transactor.cpp:302-306
    return not (flags & TF_UNIVERSAL_MASK)

def calculate_base_fee(base=10, signer_count=0, key_type_known=True,
                       signer_is_account=True, account_exists=True,
                       password_spent=False):
    # SetRegularKey.cpp:28-49; fallback Transactor.cpp:330-346
    if key_type_known and signer_is_account and account_exists \
            and not password_spent:
        return 0
    return base + signer_count * base

def preflight(fix_master_as_regkey=True, regular_key="regkey",
              account="acct", flags=0, account_zero=False,
              fee_native=True, fee_negative=False, fee_legal=True,
              signing_key_known=True, delegate=None,
              delegate_feature=True, signature_valid=True):
    # Generic order: Transactor.h:410-435 (feature, extra features,
    # preflight1 incl. flag mask, T::preflight, preflight2).
    if delegate is not None and not delegate_feature:
        return "temDISABLED"  # Transactor.cpp:174-177
    if delegate is not None and delegate == account:
        return "temBAD_SIGNER"  # Transactor.cpp:179-181
    if not flags_ok(flags):
        return "temINVALID_FLAG"  # Transactor.cpp:87-93
    if account_zero:
        return "temBAD_SRC_ACCOUNT"  # Transactor.cpp:186-191
    if not fee_native or fee_negative or not fee_legal:
        return "temBAD_FEE"  # Transactor.cpp:213-219
    if not signing_key_known:
        return "temBAD_SIGNATURE"  # Transactor.cpp:105-114,221-222
    # SetRegularKey::preflight, SetRegularKey.cpp:51-62
    if fix_master_as_regkey and regular_key is not None \
            and regular_key == account:
        return "temBAD_REGKEY"
    if not signature_valid:
        return "temINVALID"  # preflight2, Transactor.cpp:267-274
    return "tesSUCCESS"

def check_fee(fee_paid=10, fee_due=10, balance=1000, ledger_open=True,
              fee_native=True, account_exists=True):
    # Transactor.cpp:379-442 (batch branch not modelled)
    if not fee_native:
        return "temBAD_FEE"
    if fee_paid < 0:
        return "temBAD_FEE"
    if ledger_open and fee_paid < fee_due:
        return "telINSUF_FEE_P"
    if fee_paid == 0:
        return "tesSUCCESS"
    if not account_exists:
        return "terNO_ACCOUNT"
    if balance < fee_paid:
        if balance > 0 and not ledger_open:
            return "tecINSUFF_FEE"
        return "terINSUF_FEE_B"
    return "tesSUCCESS"

def preclaim(account_exists=True, seq="current", prior_ok=True,
             last_ledger_ok=True, already=False,
             sign_result="tesSUCCESS", fee_result="tesSUCCESS",
             delegate=None, delegate_exists=True):
    # Order: applySteps.cpp:196-221; branches Transactor.cpp:480-579,
    # 314-328. Base preclaim tesSUCCESS: Transactor.h:232-238.
    if not account_exists:
        return "terNO_ACCOUNT"  # checkSeqProxy 489-495
    if seq == "future":
        return "terPRE_SEQ"  # 509-517
    if seq == "past":
        return "tefPAST_SEQ"  # 518-522
    if not prior_ok:
        return "tefWRONG_PRIOR"  # 566-569
    if not last_ledger_ok:
        return "tefMAX_LEDGER"  # 571-573
    if already:
        return "tefALREADY"  # 575-576
    if sign_result != "tesSUCCESS":
        return sign_result  # checkSign before fee
    if fee_result != "tesSUCCESS":
        return fee_result
    if delegate is not None and not delegate_exists:
        return "tecNO_DELEGATE_PERMISSION"  # 321-325
    return "tesSUCCESS"

def check_single_sign(signer="acct", account="acct",
                      regular_key="regkey", master_disabled=False,
                      fix_master_as_regkey=True, key_type_known=True,
                      account_exists=True):
    # Dispatch Transactor.cpp:755-773; branches 832-891
    if not key_type_known:
        return "tefBAD_AUTH"  # 759-763
    if not account_exists:
        return "terNO_ACCOUNT"  # 769-771
    if fix_master_as_regkey:  # 842-864
        if regular_key is not None and regular_key == signer:
            return "tesSUCCESS"
        if not master_disabled and signer == account:
            return "tesSUCCESS"
        if master_disabled and signer == account:
            return "tefMASTER_DISABLED"
        return "tefBAD_AUTH"
    # fix off, 866-891
    if signer == account:
        if master_disabled:
            return "tefMASTER_DISABLED"
        return "tesSUCCESS"
    if regular_key is not None and regular_key == signer:
        return "tesSUCCESS"
    if regular_key is not None:
        return "tefBAD_AUTH"
    return "tefBAD_AUTH_MASTER"

def check_multi_sign(signers, signer_list, quorum):
    # Transactor.cpp:893-1063. signers: list of dicts with account,
    # key_account (hash of signing pubkey), key_type_known,
    # root_exists, root_regular_key, root_master_disabled.
    # signer_list: dict account -> weight, or None if no list.
    if signer_list is None:
        return "tefNOT_MULTI_SIGNING"  # 902-910
    weight_sum = 0
    for s in signers:
        if s["account"] not in signer_list:
            return "tefBAD_SIGNATURE"  # 942-957
        if not s.get("key_type_known", True):
            return "tefBAD_SIGNATURE"  # 966-971
        if s["key_account"] == s["account"]:
            # phantom or master, 1008-1023
            if s.get("root_exists", True) and \
                    s.get("root_master_disabled", False):
                return "tefMASTER_DISABLED"
        else:
            # regular key of signer account, 1025-1048
            if not s.get("root_exists", True):
                return "tefBAD_SIGNATURE"
            if s.get("root_regular_key") is None:
                return "tefBAD_SIGNATURE"
            if s["key_account"] != s["root_regular_key"]:
                return "tefBAD_SIGNATURE"
        weight_sum += signer_list[s["account"]]  # 1050-1051
    if weight_sum < quorum:
        return "tefBAD_QUORUM"  # 1054-1059
    return "tesSUCCESS"

def do_apply(account_exists=True, regular_key_field="newkey",
             stored_regular_key="oldkey", master_disabled=False,
             signer_list_exists=False, minimum_fee=10,
             password_spent=False):
    # SetRegularKey.cpp:64-91. Returns (result, account-root dict).
    if not account_exists:
        return "tefINTERNAL", None  # 67-69
    root = {"sfRegularKey": stored_regular_key,
            "lsfPasswordSpent": password_spent,
            "lsfDisableMaster": master_disabled, "updated": False}
    if minimum_fee == 0:
        root["lsfPasswordSpent"] = True  # 71-72
    if regular_key_field is not None:
        root["sfRegularKey"] = regular_key_field  # 74-77
    else:
        if master_disabled and not signer_list_exists:
            return "tecNO_ALTERNATIVE_KEY", root  # 80-83, key kept
        root["sfRegularKey"] = None  # 85 makeFieldAbsent
    root["updated"] = True  # 88
    return "tesSUCCESS", root

def setaccount_disable_master(set_flag=True, clear_flag=False,
                              master_disabled=False, sig_with_master=True,
                              regular_key="regkey",
                              signer_list_exists=False):
    # SetAccount.cpp:398-424; sigWithMaster 340-351
    if set_flag and not master_disabled:
        if not sig_with_master:
            return "tecNEED_MASTER_KEY", master_disabled
        if regular_key is None and not signer_list_exists:
            return "tecNO_ALTERNATIVE_KEY", master_disabled
        return "tesSUCCESS", True
    if clear_flag and master_disabled:
        return "tesSUCCESS", False
    return "tesSUCCESS", master_disabled

CASES = []
def case(name):
    def deco(fn):
        CASES.append((name, fn)); return fn
    return deco

# A1 format / flags / object / fee
@case("tx_format_type5_not_delegatable_optional_regkey")
def _(): return TX_TYPE == 5 and not DELEGATABLE and MACRO_AMENDMENTS is None and TX_FIELDS == {"sfRegularKey": "soeOPTIONAL"}
@case("flags_universal_only_mask")
def _(): return preflight(flags=0x00010000) == "temINVALID_FLAG" and preflight(flags=TF_FULLY_CANONICAL_SIG) == "tesSUCCESS" and preflight(flags=TF_UNIVERSAL) == "tesSUCCESS"
@case("account_root_regkey_optional_and_flag_values")
def _(): return LT_ACCOUNT_ROOT == 0x0061 and ACCOUNT_ROOT_FIELDS["sfRegularKey"] == "soeOPTIONAL" and SF_REGULAR_KEY_FIELD == ("ACCOUNT", 8) and LSF_DISABLE_MASTER == 0x00100000 and LSF_PASSWORD_SPENT == 0x00010000
@case("consequences_blocker")
def _(): return CONSEQUENCES == "Blocker"
@case("base_fee_password_armed_master_zero")
def _(): return calculate_base_fee() == 0
@case("base_fee_password_spent_normal")
def _(): return calculate_base_fee(password_spent=True) == 10
@case("base_fee_nonmaster_or_unknown_or_missing_normal")
def _(): return calculate_base_fee(signer_is_account=False) == 10 and calculate_base_fee(key_type_known=False) == 10 and calculate_base_fee(account_exists=False) == 10
@case("base_fee_multisign_signer_count")
def _(): return calculate_base_fee(signer_is_account=False, signer_count=3) == 40 and calculate_base_fee(password_spent=True, signer_count=1) == 20
# A2 preflight
@case("preflight_master_as_regkey_fix_on_bad_regkey")
def _(): return preflight(regular_key="acct") == "temBAD_REGKEY"
@case("preflight_master_as_regkey_fix_off_ok")
def _(): return preflight(fix_master_as_regkey=False, regular_key="acct") == "tesSUCCESS"
@case("preflight_regkey_absent_or_other_fix_on_ok")
def _(): return preflight(regular_key=None) == "tesSUCCESS" and preflight(regular_key="other") == "tesSUCCESS"
@case("generic_preflight_zero_account_bad_src")
def _(): return preflight(account_zero=True) == "temBAD_SRC_ACCOUNT"
@case("generic_preflight_bad_fee")
def _(): return preflight(fee_negative=True) == "temBAD_FEE" and preflight(fee_native=False) == "temBAD_FEE" and preflight(fee_legal=False) == "temBAD_FEE"
@case("generic_preflight_bad_signing_key_tem_bad_signature")
def _(): return preflight(signing_key_known=False) == "temBAD_SIGNATURE"
@case("generic_preflight_delegate_same_account_bad_signer")
def _(): return preflight(delegate="acct") == "temBAD_SIGNER" and preflight(delegate="del", delegate_feature=False) == "temDISABLED"
@case("generic_preflight2_bad_signature_invalid")
def _(): return preflight(signature_valid=False) == "temINVALID"
# A3 preclaim
@case("preclaim_order_seq_sign_fee")
def _(): return preclaim(seq="future", sign_result="tefBAD_AUTH", fee_result="telINSUF_FEE_P") == "terPRE_SEQ" and preclaim(sign_result="tefBAD_AUTH", fee_result="telINSUF_FEE_P") == "tefBAD_AUTH"
@case("preclaim_no_account_ter_no_account")
def _(): return preclaim(account_exists=False) == "terNO_ACCOUNT"
@case("preclaim_past_seq_tef_past_seq")
def _(): return preclaim(seq="past") == "tefPAST_SEQ"
@case("preclaim_prior_max_already")
def _(): return preclaim(prior_ok=False) == "tefWRONG_PRIOR" and preclaim(last_ledger_ok=False) == "tefMAX_LEDGER" and preclaim(already=True) == "tefALREADY"
@case("preclaim_fee_insufficient_open_tel_insuf_fee_p")
def _(): return check_fee(fee_paid=5, fee_due=10) == "telINSUF_FEE_P" and check_fee(fee_paid=5, fee_due=10, ledger_open=False) == "tesSUCCESS"
@case("preclaim_fee_balance_closed_tec_insuff_fee")
def _(): return check_fee(fee_paid=10, balance=5, ledger_open=False) == "tecINSUFF_FEE"
@case("preclaim_fee_balance_open_ter_insuf_fee_b")
def _(): return check_fee(fee_paid=10, fee_due=10, balance=5) == "terINSUF_FEE_B" and check_fee(fee_paid=10, balance=0, ledger_open=False) == "terINSUF_FEE_B"
@case("preclaim_fee_zero_skips_balance")
def _(): return check_fee(fee_paid=0, fee_due=0, balance=0, account_exists=False) == "tesSUCCESS"
@case("preclaim_permission_delegate_missing")
def _(): return preclaim(delegate="del", delegate_exists=False) == "tecNO_DELEGATE_PERMISSION" and preclaim() == "tesSUCCESS"
@case("preclaim_default_success_no_override")
def _(): return preclaim(fee_result=check_fee()) == "tesSUCCESS"
# A4 signing
@case("sign_fix_on_regular_key_ok_master_disabled")
def _(): return check_single_sign(signer="regkey", master_disabled=True) == "tesSUCCESS"
@case("sign_fix_on_master_enabled_ok")
def _(): return check_single_sign(signer="acct") == "tesSUCCESS"
@case("sign_fix_on_master_disabled_tef_master_disabled")
def _(): return check_single_sign(signer="acct", master_disabled=True) == "tefMASTER_DISABLED"
@case("sign_fix_on_other_key_tef_bad_auth")
def _(): return check_single_sign(signer="stranger") == "tefBAD_AUTH" and check_single_sign(signer="stranger", regular_key=None) == "tefBAD_AUTH"
@case("sign_fix_on_legacy_regkey_equals_account_ok")
def _(): return check_single_sign(signer="acct", regular_key="acct", master_disabled=True) == "tesSUCCESS"
@case("sign_fix_off_master_enabled_and_disabled")
def _(): return check_single_sign(fix_master_as_regkey=False) == "tesSUCCESS" and check_single_sign(fix_master_as_regkey=False, master_disabled=True) == "tefMASTER_DISABLED"
@case("sign_fix_off_regular_key_ok")
def _(): return check_single_sign(fix_master_as_regkey=False, signer="regkey", master_disabled=True) == "tesSUCCESS"
@case("sign_fix_off_other_with_regkey_tef_bad_auth")
def _(): return check_single_sign(fix_master_as_regkey=False, signer="stranger") == "tefBAD_AUTH"
@case("sign_fix_off_other_no_regkey_tef_bad_auth_master")
def _(): return check_single_sign(fix_master_as_regkey=False, signer="stranger", regular_key=None) == "tefBAD_AUTH_MASTER"
@case("sign_unknown_key_type_tef_bad_auth")
def _(): return check_single_sign(key_type_known=False) == "tefBAD_AUTH" and check_single_sign(account_exists=False) == "terNO_ACCOUNT"
@case("multi_no_signer_list_tef_not_multi_signing")
def _(): return check_multi_sign([], None, 1) == "tefNOT_MULTI_SIGNING"
@case("multi_quorum_not_met_tef_bad_quorum")
def _(): return check_multi_sign([{"account": "a", "key_account": "a"}], {"a": 1, "b": 1}, 2) == "tefBAD_QUORUM"
@case("multi_quorum_met_phantom_and_master_ok")
def _(): return check_multi_sign([{"account": "a", "key_account": "a", "root_exists": False}, {"account": "b", "key_account": "b"}], {"a": 1, "b": 1}, 2) == "tesSUCCESS"
@case("multi_signer_not_in_list_or_unknown_key_tef_bad_signature")
def _(): return check_multi_sign([{"account": "x", "key_account": "x"}], {"a": 1}, 1) == "tefBAD_SIGNATURE" and check_multi_sign([{"account": "a", "key_account": "a", "key_type_known": False}], {"a": 1}, 1) == "tefBAD_SIGNATURE"
@case("multi_master_disabled_signer_tef_master_disabled")
def _(): return check_multi_sign([{"account": "a", "key_account": "a", "root_master_disabled": True}], {"a": 1}, 1) == "tefMASTER_DISABLED"
@case("multi_regular_key_signer_ok_and_mismatch")
def _(): ok = check_multi_sign([{"account": "a", "key_account": "rk", "root_regular_key": "rk"}], {"a": 1}, 1); bad = check_multi_sign([{"account": "a", "key_account": "rk", "root_regular_key": "other"}], {"a": 1}, 1); none = check_multi_sign([{"account": "a", "key_account": "rk", "root_regular_key": None}], {"a": 1}, 1); return ok == "tesSUCCESS" and bad == "tefBAD_SIGNATURE" and none == "tefBAD_SIGNATURE"
# A5 apply + SetAccount interplay
@case("apply_set_regkey_overwrites")
def _(): r, root = do_apply(); return r == "tesSUCCESS" and root["sfRegularKey"] == "newkey" and root["updated"]
@case("apply_set_regkey_master_disabled_no_signers_ok")
def _(): r, root = do_apply(master_disabled=True, signer_list_exists=False); return r == "tesSUCCESS" and root["sfRegularKey"] == "newkey"
@case("apply_remove_regkey_master_enabled_or_signers_ok")
def _(): a = do_apply(regular_key_field=None); b = do_apply(regular_key_field=None, master_disabled=True, signer_list_exists=True); c = do_apply(regular_key_field=None, stored_regular_key=None); return a[0] == b[0] == c[0] == "tesSUCCESS" and a[1]["sfRegularKey"] is None and b[1]["sfRegularKey"] is None
@case("apply_remove_regkey_master_disabled_no_signers_no_alternative")
def _(): r, root = do_apply(regular_key_field=None, master_disabled=True, signer_list_exists=False); return r == "tecNO_ALTERNATIVE_KEY" and root["sfRegularKey"] == "oldkey" and not root["updated"]
@case("apply_missing_account_tef_internal")
def _(): return do_apply(account_exists=False)[0] == "tefINTERNAL"
@case("apply_password_spent_set_only_zero_minimum_fee")
def _(): a = do_apply(minimum_fee=0)[1]; b = do_apply(minimum_fee=10)[1]; return a["lsfPasswordSpent"] and not b["lsfPasswordSpent"]
@case("accountset_disable_master_requires_alternative")
def _(): return setaccount_disable_master(regular_key=None) == ("tecNO_ALTERNATIVE_KEY", False) and setaccount_disable_master(regular_key="rk") == ("tesSUCCESS", True) and setaccount_disable_master(regular_key=None, signer_list_exists=True) == ("tesSUCCESS", True)
@case("accountset_disable_master_master_signed_and_clear")
def _(): return setaccount_disable_master(sig_with_master=False) == ("tecNEED_MASTER_KEY", False) and setaccount_disable_master(set_flag=False, clear_flag=True, master_disabled=True) == ("tesSUCCESS", False)

def main():
    results = []
    for name, fn in CASES:
        try:
            ok = bool(fn()); detail = "ok" if ok else "assertion false"
        except Exception as exc:
            ok, detail = False, f"{type(exc).__name__}: {exc}"
        results.append({"case": name, "pass": ok, "detail": detail})
    payload = {"pin": PIN, "cases": results,
               "passed": sum(r["pass"] for r in results),
               "total": len(results),
               "overall_pass": all(r["pass"] for r in results)}
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    payload["digest"] = hashlib.sha256(canonical.encode()).hexdigest()
    print(json.dumps(payload, indent=2, sort_keys=True))
    print(f"HARNESS {'PASS' if payload['overall_pass'] else 'FAIL'}: "
          f"{payload['passed']}/{payload['total']} cases passed", file=sys.stderr)
    print(f"digest: {payload['digest']}", file=sys.stderr)
    return 0 if payload["overall_pass"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
