#!/usr/bin/env bash
# Keep the original input intact. Gate PASS on both read count and Q30.
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
input="$root/datasets/synthetic/library_qc.tsv"
output="$root/results/tables/linux_qc.tsv"
python3 "$root/scripts/validate_qc.py"
export LC_ALL=C
mkdir -p "$(dirname "$output")"
awk 'BEGIN {FS=OFS="\t"} {sub(/\r$/, "")} NR==1 {print $0,"qc_status"; next} {
  status=($3>=1000000 && $4>=90) ? "PASS" : "REVIEW";
  print $0,status
}' "$input" > "$output"
printf 'Samples by QC status:\n'
awk -F '\t' 'NR>1 {n[$5]++} END {for (s in n) print s,n[s]}' "$output" | sort
