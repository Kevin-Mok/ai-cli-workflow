function du --wraps du --description 'du: route GNU du calls to bdu when output matches'
    set -l raw $argv
    set -l out
    set -l ok 1
    set -l want 0
    set -l reason 'GNU du output kept: bdu only matches summarize/blocksize forms'
    set -l i 1
    set -l n (count $argv)
    while test $i -le $n
        set -l a $argv[$i]
        if string match -q -- '--*' $a
            switch $a
                case --apparent-size
                    set -a out -a
                    set want 1
                case --summarize
                    set -a out -s
                    set want 1
                case --total
                    set -a out -c
                    set want 1
                case --human-readable --si
                    set -a out $a
                case --exclude
                    set i (math $i + 1)
                    set -a out -E $argv[$i]
                case '--exclude=*'
                    set -a out -E (string sub -s 11 -- $a)
                case '--max-depth=*'
                    set ok 0
                    set reason 'bdu has no depth listing'
                case --all
                    set ok 0
                    set reason 'GNU -a (all files) unsupported by bdu'
                case '*'
                    set ok 0
                    set reason "unsupported GNU du flag $a"
            end
        else if string match -q -- '-*' $a
            set -l chars (string sub -s 2 -- $a)
            set -l j 1
            while test $j -le (string length -- $chars)
                set -l c (string sub -s $j -l 1 -- $chars)
                switch $c
                    case s c
                        set -a out -$c
                        set want 1
                    case h m k b x l L
                        set -a out -$c
                        if contains -- $c m k b
                            set want 1
                        end
                    case a
                        set ok 0
                        set reason 'GNU -a (all files) unsupported by bdu'
                    case d
                        set ok 0
                        set reason 'bdu has no depth listing'
                    case B t
                        set -a out -$c
                        if test (string length -- $chars) -eq $j
                            set i (math $i + 1)
                            set -a out $argv[$i]
                            set want 1
                        else
                            set -a out (string sub -s (math $j + 1) -- $chars)
                            set j (string length -- $chars)
                            set want 1
                        end
                    case '*'
                        set ok 0
                        set reason "unsupported GNU du flag -$c"
                end
                set j (math $j + 1)
            end
        else
            set -a out $a
        end
        set i (math $i + 1)
    end
    if test $ok -eq 1; and test $want -eq 1
        if isatty 2
            echo 'du: bdu (blood)' >&2
        end
        command bdu --no-tui $out
    else
        if isatty 2; and set -q DU_EXPLAIN
            echo "du: GNU du ($reason)" >&2
        end
        command du $raw
    end
end
