#!/usr/bin/env bash
# Content-addressed build cache for single-file cargo scripts (tfwr_sim.rs and its copies).
#
#   cargo [+toolchain] -Zscript [-q|--quiet] FILE.rs ARGS...
#
# Every session copies the simulator to its own worktree or scratchpad, and cargo keys its
# script build cache by path, so each identical copy was compiled again (~60 CPU-s and 5+ min of
# wall time under load, fat LTO). This wrapper keys the built binary by the script's content and
# toolchain instead, builds a content once (other sessions wanting the same content wait on a
# lock instead of compiling it in parallel), then runs the cached binary with ARGS.
# Anything else, and any doubt, goes straight to the real cargo. TFWR_CARGO_SHIM_OFF=1 bypasses it.
REAL=/data/.cargo/bin/cargo
# The whole script is one function, read in full before it runs, so replacing this file (always via
# a new file and mv) cannot change an instance that is waiting on a build lock.
main() {
  [ -n "$TFWR_CARGO_SHIM_OFF" ] && exec "$REAL" "$@"

  args=("$@")
  n=${#args[@]}
  i=0
  tc=""
  zs=0
  quiet=()
  while [ "$i" -lt "$n" ]; do
    a=${args[$i]}
    case "$a" in
      +*) [ "$i" -eq 0 ] || exec "$REAL" "$@"; tc=${a#+} ;;
      -Zscript) zs=1 ;;
      -q|--quiet) quiet=(-q) ;;
      *.rs) break ;;
      *) exec "$REAL" "$@" ;;
    esac
    i=$((i + 1))
  done
  [ "$zs" = 1 ] && [ -n "$tc" ] && [ "$i" -lt "$n" ] || exec "$REAL" "$@"
  script=${args[$i]}
  rest=("${args[@]:$((i + 1))}")
  [ -f "$script" ] || exec "$REAL" "$@"
  [ "${rest[0]-}" = "--" ] && exec "$REAL" "$@"
  # build-affecting environment, or a script that pulls in other files: not content-addressable here
  [ -n "${RUSTFLAGS-}${CARGO_ENCODED_RUSTFLAGS-}${RUSTC-}${RUSTC_WRAPPER-}${CARGO_TARGET_DIR-}${CARGO_BUILD_TARGET-}${RUSTUP_TOOLCHAIN-}" ] && exec "$REAL" "$@"
  for _v in ${!CARGO_PROFILE_*}; do [ -n "${!_v-}" ] && exec "$REAL" "$@"; done

  tcdir=${RUSTUP_HOME:-/data/.rustup}/toolchains/$tc-x86_64-unknown-linux-gnu
  cache=${TFWR_BIN_CACHE_DIR:-/data/.cache/tfwr_bin}

  # CPU-signature key for `-C target-cpu=native` so a shared binary cache stays safe across hosts.
  if [ -n "${TFWR_NATIVE_OFF-}" ]; then
    cpuid=generic
    nat_flags=()
  else
    if [ -r /sys/devices/system/cpu/modalias ]; then
      read -r cpuid < /sys/devices/system/cpu/modalias 2>/dev/null || cpuid=""
    else
      cpuid=""
    fi
    if [ -z "$cpuid" ]; then
      cpuid=$(awk -F: '/^(vendor_id|cpu family|model|stepping|flags)[ \t]*:/{gsub(/[ \t]+/,"_",$1); gsub(/[ \t]+/,"_",$2); printf "%s:%s;",$1,$2; if (/^flags/) exit}' /proc/cpuinfo 2>/dev/null || uname -m)
    fi
    nat_flags=(-C target-cpu=native)
  fi

  # Fast path on repeated runs of the exact same (script inode/mtime/size, rustc mtime/size, cpuid):
  # avoids spawning 2x grep + sha256sum over a 2.8 MB source file + awk + mkdir + touch (~20ms -> ~2ms).
  if [ -z "${TFWR_PGO_OFF-}" ] && [ -d "$cache" ]; then
    if [[ "$script" == /* ]]; then abs=$script; else abs=$PWD/$script; fi
    fcache=$cache/fast.${abs//\//_}.${tc}.ref
    if [ -r "$fcache" ]; then
      read -r c_sig c_bin c_cpu < "$fcache" 2>/dev/null || c_sig=""
      if [ -n "$c_sig" ] && [ "$c_cpu" = "$cpuid" ] && [ -x "$c_bin" ] && [ -e "${c_bin%.bin}.pgo" ]; then
        cur_sig=$(stat -L -c '%d:%i:%s:%Y' -- "$abs" "$tcdir/bin/rustc" 2>/dev/null) || cur_sig=""
        cur_sig=${cur_sig//$'\n'//}
        if [ "$cur_sig" = "$c_sig" ]; then
          read -r _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ni _ < /proc/self/stat 2>/dev/null || _ni=0
          [ "${_ni:-0}" -lt 3 ] && exec nice -n "$((3 - ${_ni:-0}))" "$c_bin" "${rest[@]}"
          exec "$c_bin" "${rest[@]}"
        fi
      fi
    fi
  fi

  grep -q 'include_str!\|#\[path\|include!(' "$script" && exec "$REAL" "$@"
  grep 'include_bytes!' "$script" | grep -vq 'include_bytes!(file!())' && exec "$REAL" "$@"

  # the compiler itself (not the channel manifest, which a `rustup component add` also rewrites)
  drivers=("$tcdir"/lib/librustc_driver-*.so)
  [ -f "${drivers[0]}" ] || exec "$REAL" "$@"
  tcid=$(stat -c '%n:%Y:%s' "$tcdir/bin/rustc" "${drivers[@]}" | tr '\n' ' ') || exec "$REAL" "$@"
  sum=$(sha256sum < "$script") || exec "$REAL" "$@"
  key=$(printf '%s\n%s\n%s\n%s\n' "${sum%% *}" "$tc" "$tcid" "$cpuid" | sha256sum)
  key=${key:0:32}

  bin=$cache/$key.bin
  [ -d "$cache" ] || mkdir -p "$cache" 2>/dev/null || exec "$REAL" "$@"

  # Profile-guided build: -18% CPU per run on run_reset, identical output. Built with rustc directly
  # (crate name tfwr_sim, no -C metadata) so symbol names match the shared profile, which is trained
  # on main's simulator; functions a copy has changed just go unprofiled. Only for scripts whose cargo
  # frontmatter is main's (the flags below are what cargo passes for it).
  prof=${TFWR_PGO_PROFILE:-/data/.cache/tfwr_pgo/tfwr_sim.profdata}
  FRONT=4270fc65b0fa54b669b44508c2be960eca7568af21dbcb33ea95889d51a8ac86
  pgo_ok=0
  if [ -f "$prof" ] && [ -z "$TFWR_PGO_OFF" ]; then
    front=$(awk 'NR==1{next} {print} /^---$/ && NR>2 {exit}' "$script" | sha256sum)
    [ "${front%% *}" = "$FRONT" ] && pgo_ok=1
  fi
  # BOLT on top of the profile-guided build (post-link basic-block reordering, function clustering and
  # hot/cold splitting from the profile pgo_train.sh writes next to the PGO profile): about another
  # 1% of cycles on run_reset, 2% on the maze leaderboard, identical output. Used only when llvm-bolt
  # ($TFWR_BOLT, else <profile dir>/bolt/bin/llvm-bolt, else PATH) and a BOLT profile at least as new
  # as the PGO profile are both there; anything missing or failing leaves the plain profile-guided
  # binary. Functions a copy has changed since training are detected as stale by BOLT and left as the
  # compiler laid them out. TFWR_BOLT_OFF=1 skips it.
  bolt_ok=0
  if [ "$pgo_ok" = 1 ] && [ -z "${TFWR_BOLT_OFF-}" ]; then
    bprof=${prof%.profdata}.fdata
    bolt=${TFWR_BOLT-}
    [ -n "$bolt" ] || bolt=${prof%/*}/bolt/bin/llvm-bolt
    [ -x "$bolt" ] || bolt=$(command -v llvm-bolt 2>/dev/null)
    [ -n "$bolt" ] && [ -x "$bolt" ] && [ -f "$bprof" ] && [ ! "$prof" -nt "$bprof" ] && bolt_ok=1
  fi
  # pgo_build OUT [nice]: builds the script into OUT, true on success
  pgo_build() {
    local d relocs=()
    d=$(mktemp -d "$cache/pgo_build.XXXXXX") || return 1
    cp "$script" "$d/tfwr_sim.rs" || { rm -rf "$d"; return 1; }
    # BOLT needs the link-time relocations kept in the binary; they change no code
    [ "$bolt_ok" = 1 ] && relocs=(-C link-arg=-Wl,-q)
    # Code generation flags are shared with pgo_train.sh (the BOLT profile only fits a binary generated
    # by exactly these): change them in both places. The 2 MB segment alignment is what lets the
    # simulator put its own text on huge pages at startup (enable_text_hugepages).
    if (cd "$d" && nice -n "${2:-0}" "${RUSTUP_HOME:-/data/.rustup}/toolchains/$tc-x86_64-unknown-linux-gnu/bin/rustc" \
        --edition=2021 tfwr_sim.rs --crate-name tfwr_sim --crate-type bin -C opt-level=3 -C panic=abort -C lto=fat \
        -C codegen-units=1 -C debuginfo=line-tables-only "${nat_flags[@]}" \
        -C link-arg=-Wl,-z,max-page-size=2097152 -C link-arg=-Wl,-z,common-page-size=2097152 "${relocs[@]}" \
        -Z crate-attr='feature(frontmatter)' -Z crate-attr='allow(unused_features)' \
        -Cprofile-use="$prof" -Cllvm-args=-no-pgo-warn-mismatch -o out >/dev/null 2>&1) \
        && [ -x "$d/out" ] && cmp -s "$script" "$d/tfwr_sim.rs" && [ "$(sha256sum < "$script")" = "$sum" ]; then
      built="profile-guided build"
      # the rewritten binary replaces the compiler's only if llvm-bolt succeeds and the result starts
      if [ "$bolt_ok" = 1 ] && nice -n "${2:-0}" "$bolt" "$d/out" -o "$d/out.bolt" -data="$bprof" \
          -reorder-blocks=ext-tsp -reorder-functions=cdsort -split-functions -split-all-cold -split-eh -icf=safe \
          -update-debug-sections >/dev/null 2>&1 \
          && chmod +x "$d/out.bolt" && "$d/out.bolt" --help >/dev/null 2>&1 </dev/null; then
        mv -f "$d/out.bolt" "$d/out" && built="profile-guided build + BOLT"
      fi
      chmod +x "$d/out" && mv -f "$d/out" "$1"
      local ok=$?
      rm -rf "$d"
      return $ok
    fi
    rm -rf "$d"
    return 1
  }

  hit=1
  if [ ! -x "$bin" ]; then
    hit=0
    exec 9>"$cache/$key.lock" || exec "$REAL" "$@"
    flock 9
    if [ ! -x "$bin" ]; then
      if [ "$pgo_ok" = 1 ] && pgo_build "$cache/$key.tmp.$$"; then
        [ ${#quiet[@]} -eq 0 ] && echo "    Finished tfwr_sim ($built, shared by content: $bin)" >&2
        mv -f "$cache/$key.tmp.$$" "$bin" && : > "$cache/$key.pgo"
      fi
    fi
    if [ ! -x "$bin" ]; then
      exe=$(cd "$(dirname "$script")" && "$REAL" "+$tc" -Zscript build "${quiet[@]}" --manifest-path "$(basename "$script")" \
        --message-format=json-render-diagnostics | sed -n 's/.*"executable":"\([^"]*\)".*/\1/p' | tail -n 1)
      if [ -z "$exe" ] || [ ! -x "$exe" ] || [ "$(sha256sum < "$script")" != "$sum" ]; then
        flock -u 9
        exec "$REAL" "$@"
      fi
      tmp=$cache/$key.tmp.$$
      cp "$exe" "$tmp" && chmod +x "$tmp" && mv -f "$tmp" "$bin" || { rm -f "$tmp"; flock -u 9; exec "$REAL" "$@"; }
    fi
    # now and then, drop binaries nobody has run for a week (and builds that were killed)
    if [ $((RANDOM % 32)) -eq 0 ]; then
      find "$cache" -maxdepth 1 -type f -mtime +7 -delete 2>/dev/null
      find "$cache" -maxdepth 1 -type d -name 'pgo_build.*' -mmin +60 -exec rm -rf {} + 2>/dev/null
    fi
    flock -u 9
    exec 9>&-
  fi
  touch -c "$bin" 2>/dev/null
  # a plain build (frontmatter changed later, or built before the profile existed): from its second
  # run on, rebuild it once in the background against the profile and swap it in
  if [ "$hit" = 1 ] && [ "$pgo_ok" = 1 ] && [ ! -e "$cache/$key.pgo" ]; then
    (
      exec 8>"$cache/$key.pgo.lock"
      flock -n 8 || exit 0
      [ -e "$cache/$key.pgo" ] && exit 0
      # at most two background builds machine-wide (fat LTO needs ~1.5 GB each); a later run retries
      exec 7>"$cache/pgo_slot.0"
      if ! flock -n 7; then
        exec 7>"$cache/pgo_slot.1"
        flock -n 7 || exit 0
      fi
      pgo_build "$cache/$key.tmp.pgo.$$" 5 && mv -f "$cache/$key.tmp.pgo.$$" "$bin"
      rm -f "$cache/$key.tmp.pgo.$$"
      # a failed profile build is not retried for this content
      : > "$cache/$key.pgo"
    ) </dev/null >/dev/null 2>&1 &
    disown 2>/dev/null
  fi
  if [ -z "${TFWR_PGO_OFF-}" ] && [ -n "${fcache-}" ] && [ -e "$cache/$key.pgo" ] && [ -n "${abs-}" ]; then
    cur_sig=$(stat -L -c '%d:%i:%s:%Y' -- "$abs" "$tcdir/bin/rustc" 2>/dev/null) || cur_sig=""
    cur_sig=${cur_sig//$'\n'//}
    if [ -n "$cur_sig" ]; then
      printf '%s %s %s\n' "$cur_sig" "$bin" "$cpuid" > "$fcache.tmp.$$" 2>/dev/null && mv -f "$fcache.tmp.$$" "$fcache" 2>/dev/null || rm -f "$fcache.tmp.$$" 2>/dev/null
    fi
  fi
  # simulations are throughput work: let builds (which block a whole session) and the agents go first
  [ "$(nice)" -lt 3 ] && exec nice -n "$((3 - $(nice)))" "$bin" "${rest[@]}"
  exec "$bin" "${rest[@]}"
}
main "$@"
