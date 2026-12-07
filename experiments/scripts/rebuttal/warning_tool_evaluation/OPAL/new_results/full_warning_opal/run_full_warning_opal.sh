#!/bin/bash
# Run the full-warning instrumented OPAL (warning_tool_evaluation/OPAL/full_warning_opal_tool,
# rebuilt from the 44 successful OPAL reps) on the 8 new hold-out NJR programs, mirroring
# jcg/annotation_interface.py::static_callgraph: same image, entrypoint, timeout/heap, mounts and
# adapter arguments (--adapter OPAL --algorithm-prefix 0-CFA, SA_FRAMEWORK=OPAL). Only the
# target differs: the real program jar + its NJR jcg.conf instead of a reproducing test case.
#
# The container builds /OPAL in place (sbt publishLocal), so each program gets its own copy of
# the tool; full_warning_opal_tool/ is never written to.
#
# Output per program:  <program>/log.txt        full sbt/OPAL stdout ([UNSOUNDNESS] lines)
#                      <program>/staticcg/      JCG static call graph output
#                      <program>/docker_run.log docker client output
set -u
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
EXPERIMENTS="$(cd "$SCRIPT_DIR/../../../../../.." && pwd)"
REPO="$(cd "$EXPERIMENTS/.." && pwd)"     # programs/ and tools/ (replicate.py setup)
RESULTS="${CGRIZZ_RESULTS:-$EXPERIMENTS/data/paper_results}"
# merged full-warning tool, from the Zenodo results (replicate.py download --results)
SRC_TOOL="$RESULTS/tools/opal"
# outputs go next to the archived ones
HERE="$RESULTS/rebuttal/warning_tool_evaluation/OPAL/new_results/full_warning_opal"
mkdir -p "$HERE"
[ -d "$SRC_TOOL" ] || { echo "missing $SRC_TOOL (run: python replicate.py download --results)"; exit 1; }
IMAGE=jcg_image_annotation
TIMEOUT=350m      # STATICCG_TIMEOUT in annotation_interface.py
MEMORY=400G       # STATICCG_MEMORY  in annotation_interface.py

PROGRAMS=(
  url9ef4af9ae5_stevenreyn_RegionViewer_tgz-pJ8-net_slreynolds_ds_SecondTestJ8
  urlb090c33e5e_vikrambindal_mongodb_tgz-pJ8-vikram_demo_main_BlogDemoMainJ8
  urlb7d18764c0_steveliles_health_tgz-pJ8-com_sjl_health_SampleConfigurationJ8
  urlc3ca8aa24b_davidsan_rivercityransom_tgz-pJ8-rivercityransom_dirtytests_GangsterTestMainJ8
  urld3c7d5e997_dku_rajkumar_java_api_for_amon_tgz-pJ8-org_json_TestJ8
  urld8e41b4f7f_warrenfalk_jbox2dtest_tgz-pJ8-org_jbox2d_testbed_framework_TestbedMainJ8
  urle381b6cba7_IkarosKappler_ikrs_http_tgz-pJ8-ikrs_json_rpc_JSONRPCHandlerJ8
  urlfaa9045c2e_Azmisov_racko_ai_tgz-pJ8-client_TestingJ8
)

for P in "${PROGRAMS[@]}"; do
  OUT="$HERE/$P"
  if grep -q "\[success\]" "$OUT/log.txt" 2>/dev/null; then echo "skip $P (already done)"; continue; fi
  mkdir -p "$OUT/staticcg"
  : > "$OUT/log.txt"
  rm -rf "$OUT/opal_tool" && cp -a "$SRC_TOOL" "$OUT/opal_tool"
  # JCG project file, as replicate.py writes it for NJR (main class from the hold-out config)
  python3 - "$EXPERIMENTS" "$P" > "$OUT/jcg.conf" <<'PY'
import json, sys
experiments, p = sys.argv[1:]
cfg = json.load(open(f"{experiments}/configs/paper/pipeline_config_njr_WALA_0-CFA_8_holdout.json"))
main = next(a["main_class"] for a in cfg["analyses"] if a["program_name"] == p)
print(json.dumps({"name": p, "target": f"/repo/{p}.jar", "java": 8, "main": main,
                  "jvm_args": ["-Djava.library.path=/repo/"], "cp": [{"path": f"/repo/{p}.jar"}]}, indent=4))
PY
  NAME="staticcg_container_holdout_fullwarn_opal_${P:0:40}"
  docker rm -f "$NAME" >/dev/null 2>&1
  echo "[$(date '+%F %T')] start $P"
  docker run --name "$NAME" -e SA_FRAMEWORK=OPAL \
    --mount "type=bind,source=$REPO/programs/njr/$P,target=/repo,readonly" \
    --mount "type=bind,source=$OUT/jcg.conf,target=/jcg-conf/$P.conf,readonly" \
    --mount "type=bind,source=$OUT/staticcg,target=/staticcg" \
    --mount "type=bind,source=$OUT/log.txt,target=/log.txt" \
    --mount "type=bind,source=$OUT/opal_tool,target=/OPAL" \
    --mount "type=bind,source=$REPO/tools/wala,target=/WALA,readonly" \
    --mount "type=bind,source=$REPO/tools/soot,target=/SOOT,readonly" \
    "$IMAGE" "$TIMEOUT" "$MEMORY" runMain Evaluation \
      --input /jcg-conf/ --output /staticcg --adapter OPAL \
      --algorithm-prefix 0-CFA --project-prefix "$P" --debug \
    > "$OUT/docker_run.log" 2>&1
  RC=$?
  # The entrypoint keeps going after a failed OPAL build (sbt publishLocal) and then analyzes with
  # the image's pre-installed upstream OPAL -- such a run has no probes and is invalid.
  if grep -q "Compilation failed\|(Compile / compileIncremental)" "$OUT/docker_run.log"; then
    mv "$OUT/log.txt" "$OUT/log.INVALID_build_failed.txt"
    echo "[$(date '+%F %T')] end $P INVALID: OPAL build failed (see docker_run.log)"
  else
    echo "[$(date '+%F %T')] end $P exit=$RC unsoundness_lines=$(grep -c '\[UNSOUNDNESS\]' "$OUT/log.txt")"
  fi
  docker rm "$NAME" >/dev/null 2>&1
done
