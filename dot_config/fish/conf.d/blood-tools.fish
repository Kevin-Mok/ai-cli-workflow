# Blood CLI defaults, managed by linux-config.
#
# Two layers, both reversible:
#   1. PATH shims for rg, fd, du, jq and awk, so scripts and coding agents get
#      the Blood drop-ins too. `BLOOD_SHIM_OFF=1` runs the classic binaries and
#      the fallbacks are logged in ~/.local/state/blood/shim-fallback.log.
#   2. Fish functions for the rest of the drop-in set, so a typed or scripted
#      command resolves to the Blood tool even when the abbreviation does not
#      expand (fish -c, functions, plugins). A Blood tool that fails hands the
#      same call to the classic binary, except for the exit codes that mean
#      "ran fine": `diff` 1 (differences) and `grep` 1 (no match).
#
# The blood-tools shims are created once with `blood-tools shim --all`.

if test -d "$HOME/.blood/shims"
    fish_add_path --global --prepend "$HOME/.blood/shims"
end

function __blood_run -a blood fallback
    if command -sq $blood
        command $blood $argv[3..-1]
        set -l rc $status
        if test $rc -ne 0
            command $fallback $argv[3..-1]
            return
        end
        return 0
    end
    command $fallback $argv[3..-1]
end

function wc --wraps wc --description 'wc: bwc, then GNU wc when bwc fails'
    __blood_run bwc wc $argv
end

function cat --wraps cat --description 'cat: bbat, then GNU cat when bbat fails'
    __blood_run bbat cat $argv
end

function fd --wraps fd --description 'fd: bfd, then fd when bfd fails'
    __blood_run bfd fd $argv
end

function jq --wraps jq --description 'jq: bjq, then jq when bjq fails'
    __blood_run bjq jq $argv
end

function awk --wraps awk --description 'awk: bawk, then awk when bawk fails'
    __blood_run bawk awk $argv
end

function sed --wraps sed --description 'sed: bsed, then GNU sed when bsed fails'
    __blood_run bsed sed $argv
end

function sort --wraps sort --description 'sort: bsort (C locale), then GNU sort when bsort fails'
    __blood_run bsort sort $argv
end

function sha256sum --wraps sha256sum --description 'sha256sum: bhash --sha256, then GNU sha256sum'
    if command -sq bhash
        command bhash --sha256 $argv
        set -l rc $status
        if test $rc -ne 0
            command sha256sum $argv
            return
        end
        return 0
    end
    command sha256sum $argv
end

function b3sum --wraps b3sum --description 'b3sum: bhash BLAKE3, then b3sum when bhash fails'
    __blood_run bhash b3sum $argv
end

function diff --wraps diff --description 'diff: bdiff, then GNU diff when bdiff fails'
    if command -sq bdiff
        command bdiff $argv
        set -l rc $status
        if test $rc -eq 0 -o $rc -eq 1
            return $rc
        end
        command diff $argv
        return
    end
    command diff $argv
end

function grep --wraps grep --description 'grep: bgrep -n, then GNU grep when bgrep fails'
    if command -sq bgrep
        command bgrep -n $argv
        set -l rc $status
        if test $rc -eq 0 -o $rc -eq 1
            return $rc
        end
        command grep $argv
        return
    end
    command grep $argv
end
