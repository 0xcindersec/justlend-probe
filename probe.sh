#!/bin/bash
set -x
date -u
mkdir -p /tmp/out
python3 probe.py > /tmp/out/probe.log 2>&1 || true
cp probe_out.json /tmp/out/ 2>/dev/null || true
tail -c 100000 /tmp/out/probe.log
