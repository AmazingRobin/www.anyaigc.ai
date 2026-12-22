#!/usr/bin/env bash
# Rebuild all six Kling Image 4.0 pages end to end, in the order AGENTS.md requires.
# Safe to rerun: the generator rewrites zh and en from scratch, then the SEO and i18n steps are applied again.
# The ja / ko / es / de pages are rendered from the reviewed translations in drafts/i18n/kling-image-v4/out/<lang>-all.json
# (drafts/ is git-ignored: on a machine without it, re-translate with scripts/i18n/README.md first).
# Usage: bash scripts/kling_image_v4_build.sh
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONIOENCODING=utf-8
S=kling-image-v4
python scripts/kling_image_v4.py
python scripts/payments.py $S
python scripts/trust.py $S
python scripts/seo_titles.py >/dev/null
python scripts/seo_unique_specs.py $S
python - <<'PY'
import re
for lang in ("zh", "en"):
    p = f"{lang}/models/kling-image-v4.html"
    s = open(p, encoding="utf-8").read()
    # trust.py inserts its own TRUST block; the Kling markup already has its own section#trust
    s = re.sub(r"  <!-- TRUST -->\n.*?  <!-- /TRUST -->\n\n?", "", s, flags=re.S)
    open(p, "w", encoding="utf-8", newline="\n").write(s)
PY
python scripts/i18n/relink_home.py
python scripts/i18n/org_logo.py
for L in ja ko es de; do python scripts/i18n/batch.py render kling-image-v4 $L $S; done
python scripts/i18n/register.py $S
python scripts/i18n/decimal_point.py html
python scripts/i18n/relink_home.py
python scripts/i18n/org_logo.py
python scripts/kling_image_v4_register_i18n.py
python scripts/related_models.py
python scripts/aff_links.py
python scripts/check_topics.py | grep -E "kling-image-v4|ERROR|检查完成" || true
