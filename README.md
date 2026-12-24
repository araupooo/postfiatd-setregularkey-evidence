# Postfiatd SetRegularKey evidence pack

SetRegularKey transactor rules at a pinned commit:
transaction format (type 5, not delegatable, optional
sfRegularKey), universal-only flags, Blocker consequences,
one-time zero base fee for a master-signed password set,
preflight master-as-regular-key rejection under
fixMasterKeyAsRegularKey, generic preclaim order
(sequence, prior, sign, fee, permission), single-sign and
multi-sign authorization branches, apply set/remove of
the account-root regular key, the tecNO_ALTERNATIVE_KEY
lockout guard when master is disabled with no signer
list, the mirror SetAccount disable-master guard, and
result codes.
Evidence: `evidence/2026-12-25-setregularkey/`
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
