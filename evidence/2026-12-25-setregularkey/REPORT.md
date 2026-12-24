# Postfiatd SetRegularKey evidence pack

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. [FAKTA] Every source claim below
was read at that commit in a local checkout and cited by
file and line. [ANALISIS] The harness is a synthetic branch
model of those citations; it does not execute postfiatd.
[ESTIMASI] No live-network quantities are estimated.

Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`. SetRegularKey.cpp/.h,
Transactor.cpp/.h, SetAccount.cpp, and applySteps.cpp/.h
are transactor-detail files unless pathed. The transactor
itself is small (SetRegularKey.cpp is 93 lines), so the
generic authorization branches it relies on in
Transactor.cpp and the master-disable interplay in
SetAccount.cpp are cited and modelled explicitly where
they decide SetRegularKey outcomes.

## A1. Transactor, format, flags, feature gate, base fee

[FAKTA] `ttREGULAR_KEY_SET` is transaction type 5,
`Delegation::notDelegatable`, with an empty amendments
argument (`uint256{}`), `noPriv`, and one field,
`sfRegularKey`, optional
(`include/xrpl/protocol/detail/transactions.macro:129-139`;
macro parameter order at transactions.macro:24-25).
[ANALISIS] Presence of `sfRegularKey` means "set";
absence means "remove" (A5). No amendment is named in
the macro slot for this type, unlike types that name a
feature there.
[FAKTA] The class derives from `Transactor`, uses a
`Blocker` consequences factory, and declares only
`preflight`, `calculateBaseFee`, and `doApply` — no
`checkExtraFeatures`, `getFlagsMask`, or `preclaim`
override (`SetRegularKey.h:27-44`). A blocker is a
transaction that "affects the ability of subsequent
transactions to claim a fee. Eg. `SetRegularKey`"
(`src/xrpld/app/tx/applySteps.h:60-68`), and the Blocker
factory produces `TxConsequences` with the blocker
category (`applySteps.cpp:127-134`).
[FAKTA] The generic gate runs before the transactor's own
preflight: `invokePreflight` returns `temDISABLED` when
the transaction type's feature (if any) is not enabled,
then when `checkExtraFeatures` fails (base class always
true, `Transactor.h:375-379`), then flag-mask preflight,
then `T::preflight`, then signature-validity preflight
(`Transactor.h:410-435`).
[FAKTA] There are no SetRegularKey-specific flags: with
no `getFlagsMask` override, the base mask `tfUniversalMask`
applies (`Transactor.cpp:302-306`), where
`tfUniversal = tfFullyCanonicalSig (0x80000000) |
tfInnerBatchTxn (0x40000000)` and the mask is its
complement (`include/xrpl/protocol/TxFlags.h:59-63`); any
flag bit inside the mask returns `temINVALID_FLAG`
(`Transactor.cpp:87-93`).
[FAKTA] `sfRegularKey` is ACCOUNT field 8
(`include/xrpl/protocol/detail/sfields.macro:331`). On the
account root (`ltACCOUNT_ROOT`, 0x0061) it is optional,
alongside required `sfAccount`, `sfSequence`, `sfBalance`,
`sfOwnerCount`, `sfPreviousTxnID`, `sfPreviousTxnLgrSeq`
(`include/xrpl/protocol/detail/ledger_entries.macro:148-173`).
Account-root flags cited here: `lsfPasswordSpent`
0x00010000 ("password set fee is spent") and
`lsfDisableMaster` 0x00100000 ("force regular key")
(`include/xrpl/protocol/LedgerFormats.h:123-131`).
[FAKTA] Base fee: `calculateBaseFee` returns zero when
the signing public key has a known type, hashes to the
transaction account itself (master key), the account
root exists, and `lsfPasswordSpent` is not set
(`SetRegularKey.cpp:28-49`). In every other case —
password already spent, signer is not the master key,
unknown key type, or missing account root — it falls
through to `Transactor::calculateBaseFee`, which is the
fee schedule's `base` plus one extra `base` per
multisignature signer (`Transactor.cpp:330-346`).
[ANALISIS] The zero-fee path is a one-time password-set
allowance: A5 sets `lsfPasswordSpent` when the minimum
fee computes to zero, after which this branch no longer
applies.

## A2. Preflight

[FAKTA] `SetRegularKey::preflight` has exactly one check:
when `fixMasterKeyAsRegularKey` is enabled, `sfRegularKey`
is present, and it equals `sfAccount`, the result is
`temBAD_REGKEY`; otherwise `tesSUCCESS`
(`SetRegularKey.cpp:51-62`). `fixMasterKeyAsRegularKey`
is declared supported, default-yes
(`include/xrpl/protocol/detail/features.macro:113`); that
declaration alone does not establish enablement on any
live network. With the fix off, setting the regular key
to the account's own ID passes this preflight.
[FAKTA] Generic preflight around it (all transactors):
a zero source account is `temBAD_SRC_ACCOUNT`, a
non-native, negative, or illegal fee is `temBAD_FEE`, and
a non-empty signing public key of unknown type is
`temBAD_SIGNATURE` (`Transactor.cpp:186-222`); a zero
transaction ID is `temINVALID` (`Transactor.cpp:78-85`);
an `sfDelegate` equal to `sfAccount` is `temBAD_SIGNER`,
and any `sfDelegate` without `featurePermissionDelegation`
is `temDISABLED` (`Transactor.cpp:174-181`); a bad
signature in `preflight2` is `temINVALID`
(`Transactor.cpp:267-274`).

## A3. Preclaim: generic order, no override

[FAKTA] SetRegularKey defines no `preclaim`, so the base
implementation returning `tesSUCCESS` applies
(`Transactor.h:232-238`; absence of an override at
`SetRegularKey.h:27-44`). The generic preclaim pipeline
runs, in order: `checkSeqProxy`,
`checkPriorTxAndLastLedger`, `checkSign` (all NotTEC,
before any fee is charged), then `checkFee` with
`calculateBaseFee`, then `checkPermission`, then
`T::preclaim` (`applySteps.cpp:171-222`).
[FAKTA] Sequence: missing source account is
`terNO_ACCOUNT`; a future sequence is `terPRE_SEQ`; a
past sequence is `tefPAST_SEQ` (`Transactor.cpp:480-523`).
Prior-transaction/ledger checks: mismatched
`sfAccountTxnID` is `tefWRONG_PRIOR`, ledger past
`sfLastLedgerSequence` is `tefMAX_LEDGER`, and an
already-present transaction ID is `tefALREADY`
(`Transactor.cpp:551-579`).
[FAKTA] Fee: on an open ledger, paying less than the
load-scaled minimum fee is `telINSUF_FEE_P`; a zero fee
paid passes immediately (the A1 password-set case);
balance below fee paid is `tecINSUFF_FEE` on a closed
ledger with non-zero balance and `terINSUF_FEE_B`
otherwise; a missing fee-paying account is
`terNO_ACCOUNT` (`Transactor.cpp:379-442`).
[FAKTA] Permission: no `sfDelegate` passes; a delegate
with no delegate ledger object is
`tecNO_DELEGATE_PERMISSION` (code 198,
`include/xrpl/protocol/TER.h:364`), otherwise the
per-type permission check decides
(`Transactor.cpp:314-328`). [ANALISIS] Combined with
`notDelegatable` (A1), delegation is not a supported
route for this type; the exact per-type permission
outcome for a present delegate object is not modelled.

## A4. Signing and authorization (generic, cited)

[FAKTA] `checkSign` dispatches on shape: `sfSigners`
present means multi-signing; otherwise single-signing,
where an unknown signing-key type is `tefBAD_AUTH` and a
missing account root is `terNO_ACCOUNT`
(`Transactor.cpp:727-784`).
[FAKTA] Single-sign with `fixMasterKeyAsRegularKey`
enabled, in source order: signer equal to the stored
`sfRegularKey` passes; signer equal to the account with
master not disabled passes; signer equal to the account
with `lsfDisableMaster` set is `tefMASTER_DISABLED`; any
other signer is `tefBAD_AUTH`
(`Transactor.cpp:832-864`). [ANALISIS] Because the
regular-key match is tested first, a legacy account
whose stored `sfRegularKey` equals its own account ID
(the state A2's fix now prevents creating) still
authorizes its master key even with `lsfDisableMaster`
set, under the fix.
[FAKTA] Single-sign with the fix disabled: master signer
passes unless `lsfDisableMaster` (`tefMASTER_DISABLED`);
regular-key signer passes; any other signer is
`tefBAD_AUTH` when a regular key is present and
`tefBAD_AUTH_MASTER` when none is
(`Transactor.cpp:866-891`).
[FAKTA] Multi-sign: no signer list on the account is
`tefNOT_MULTI_SIGNING`; a transaction signer not in the
list, an unknown signer key type, a non-phantom signer
with no account root, a signer account with no regular
key, or a regular-key mismatch is `tefBAD_SIGNATURE`; a
signer signing with its own master key while its
`lsfDisableMaster` is set is `tefMASTER_DISABLED`; a
phantom signer (signing account not in the ledger,
signing with its own key) passes; weights are summed and
below `sfSignerQuorum` is `tefBAD_QUORUM`
(`Transactor.cpp:893-1063`, rules comment at 981-1002).
[ANALISIS] Authorization consequence for SetRegularKey
itself: whoever can sign for the account under the rules
above — master (if not disabled), current regular key,
or a quorum of the signer list — can rotate or remove
the regular key; there is no extra master-only
restriction in SetRegularKey.cpp (whole file, 28-91).

## A5. Apply: set, remove, master-disable interplay

[FAKTA] Before `doApply`, generic `Transactor::apply`
consumes the sequence (or ticket) and pays the fee from
the account root (`Transactor.cpp:670-705`).
[FAKTA] `doApply` peeks the account root; missing is
`tefINTERNAL` (`SetRegularKey.cpp:64-69`). If the
load-scaled minimum fee for the charged base fee is
zero, it sets `lsfPasswordSpent`
(`SetRegularKey.cpp:71-72`; `minimumFee` scales the base
fee by load, `Transactor.cpp:369-377`).
[FAKTA] Set branch: `sfRegularKey` present overwrites
the account root's `sfRegularKey` with the transaction
value, unconditionally — no check against
`lsfDisableMaster`, signer list, or the previous value
(`SetRegularKey.cpp:74-77`). In particular, an account
with master disabled and no signer list can still rotate
its regular key to a new key.
[FAKTA] Remove branch: `sfRegularKey` absent makes the
field absent, except when `lsfDisableMaster` is set AND
no signer list exists, which returns
`tecNO_ALTERNATIVE_KEY` (code 130, `TER.h:296`) and does
not remove the key (`SetRegularKey.cpp:78-86`). Removing
when no regular key is stored and master is enabled (or
a signer list exists) succeeds as a no-op field removal.
On success the account root is updated and `tesSUCCESS`
returned (`SetRegularKey.cpp:88-91`).
[ANALISIS] The remove guard is the lockout protection:
after removal the account must still have a signing
route — enabled master key or a signer-list quorum.
The set branch needs no such guard because a regular
key remains present afterwards.
[FAKTA] The mirror guard lives in SetAccount: setting
`asfDisableMaster` requires signing with the master key
(signing public key hashing to the account,
`SetAccount.cpp:340-351`), else `tecNEED_MASTER_KEY`
(code 142, `TER.h:308`), and requires an existing
`sfRegularKey` or signer list, else
`tecNO_ALTERNATIVE_KEY`; clearing `asfDisableMaster`
clears `lsfDisableMaster` (`SetAccount.cpp:398-424`).
[ANALISIS] Together: master can be disabled only when
an alternative signing route exists, and the last
alternative route cannot be removed while master stays
disabled; re-enabling master (clearing the flag, itself
authorized by the regular key or quorum under A4)
restores removability.

## A6. Result codes and negative cases

[FAKTA] Malformed-class (preflight): `temBAD_REGKEY`
(master as regular key under the fix), `temINVALID_FLAG`
(non-universal flag), `temBAD_SRC_ACCOUNT`, `temBAD_FEE`,
`temBAD_SIGNATURE`, `temBAD_SIGNER`, `temINVALID`,
`temDISABLED` (A1-A2; declarations at
`TER.h:87-126`).
[FAKTA] Failure/retry/claim-class (preclaim/apply):
`terNO_ACCOUNT`, `terPRE_SEQ`, `tefPAST_SEQ`,
`tefWRONG_PRIOR`, `tefMAX_LEDGER`, `tefALREADY`,
`telINSUF_FEE_P`, `terINSUF_FEE_B`, `tecINSUFF_FEE`
(136), `tecNO_DELEGATE_PERMISSION` (198),
`tefBAD_AUTH`, `tefBAD_AUTH_MASTER`, `tefMASTER_DISABLED`,
`tefNOT_MULTI_SIGNING`, `tefBAD_QUORUM`,
`tefBAD_SIGNATURE`, `tecNO_ALTERNATIVE_KEY` (130),
`tecNEED_MASTER_KEY` (142), `tefINTERNAL`
(A3-A5; `TER.h:57,165-188,216-226,296,302,308,364`).
[ANALISIS] Negative-case summary: master key as its own
regular key under the fix, non-universal flags, wrong
sequence/prior/ledger, insufficient fee or balance,
unauthorized or disabled-master signer, multi-sign
without list/quorum/valid signers, removing the last
alternative key while master is disabled, and disabling
master without an alternative or without the master
signature all fail before or at apply; rotation to a new
regular key is never blocked by the alternative-key
guard.

## What this does not prove

- The harness is a synthetic branch model of the cited
  lines; it does not execute postfiatd, signature
  verification, public-key hashing, load-based fee
  scaling, sequence/ticket consumption, or ledger
  insertion, and does not observe a ledger. Branch
  inputs (signer identity, flag state, fee amounts) are
  supplied directly.
- Amendment enablement (`fixMasterKeyAsRegularKey`,
  `featurePermissionDelegation`, batch/ticket features
  touched by generic branches) on any live network is
  not established; both fix branches are documented
  from source.
- Delegate-permission semantics beyond the missing-object
  branch, batch inner-transaction signing, simulation
  (dry-run) signing, and pseudo-account signing are
  cited at dispatch level only, not modelled.
- SignerListSet, AccountSet flags other than
  disable-master, ticket sequences in `checkSeqProxy`,
  and invariant checkers over account state are out of
  scope except where cited above.
