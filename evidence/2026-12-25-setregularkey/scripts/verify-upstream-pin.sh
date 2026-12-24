#!/usr/bin/env bash
# Fetch postfiatd at the pinned commit, verify HEAD, and grep anchor
# symbols as spot checks. The greps are anchors only: they do not
# verify every line cited in REPORT.md.
set -euo pipefail
PIN=0085a1ff885d6a446369cf73a4430f75af22be55
WORK="$(mktemp -d)"
git init -q "$WORK"
cd "$WORK"
git remote add origin https://github.com/postfiatorg/postfiatd.git
git fetch -q --depth 1 origin "$PIN"
git checkout -q FETCH_HEAD
HEAD_SHA="$(git rev-parse HEAD)"
echo "$HEAD_SHA"
test "$HEAD_SHA" = "$PIN"
echo "PIN VERIFIED: HEAD == $PIN"
grep -n "SetRegularKey::calculateBaseFee" src/xrpld/app/tx/detail/SetRegularKey.cpp
grep -n "SetRegularKey::preflight" src/xrpld/app/tx/detail/SetRegularKey.cpp
grep -n "SetRegularKey::doApply" src/xrpld/app/tx/detail/SetRegularKey.cpp
grep -n "TRANSACTION(ttREGULAR_KEY_SET, 5, SetRegularKey," include/xrpl/protocol/detail/transactions.macro
grep -n "tecNO_ALTERNATIVE_KEY = 130" include/xrpl/protocol/TER.h
grep -n "lsfDisableMaster = 0x00100000" include/xrpl/protocol/LedgerFormats.h
grep -n "Transactor::checkSingleSign" src/xrpld/app/tx/detail/Transactor.cpp
grep -n "fixMasterKeyAsRegularKey" src/xrpld/app/tx/detail/SetRegularKey.cpp
grep -n "LEDGER_ENTRY(ltACCOUNT_ROOT, 0x0061, AccountRoot, account," include/xrpl/protocol/detail/ledger_entries.macro
grep -n "ConsequencesFactory{Blocker}" src/xrpld/app/tx/detail/SetRegularKey.h
echo "UPSTREAM PIN CHECK PASS"
