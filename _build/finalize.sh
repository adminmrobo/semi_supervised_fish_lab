#!/bin/bash
set -e
cd "$(dirname "$0")"
RS=$(ls -d /root/.claude/skills/synced/*/ai-lab-retrofit)
python3 kg_gen.py >/dev/null
python3 build.py src/index.html out/index.html >/dev/null
python3 $RS/tools/retrofit.py out/index.html --kg kg/index/kg.json --refs kg/index/refs.json --meta kg/index/meta.json --backbone $RS/data/backbone_ai.json -o out/index.kg.html >/dev/null
python3 $RS/tools/check.py out/index.html out/index.kg.html --backbone $RS/data/backbone_ai.json --registry $RS/data/KG_00_registry.json --report kg/index/check_report.md >/dev/null
grep -A1 '^## 오류' kg/index/check_report.md
python3 - <<'PY'
p='out/index.kg.html'; s=open(p).read()
for a,b in [('사다리 경로','개념 순서 경로'),('사다리 사슬','개념 순서 사슬'),('// 칸 수 계산','// 항목 수 계산'),('(빈칸으로 둠)','(공란으로 둠)'),('loc 칸이','loc 항목이')]: s=s.replace(a,b)
open(p,'w').write(s)
PY
echo built
