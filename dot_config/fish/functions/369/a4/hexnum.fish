function hexnum
	# Number-base converter; named hexnum because `hex` is the voice dictation app.
	set -l usage 'usage: hexnum h <hex> | hexnum d <decimal>'
	switch $argv[1]
		case h
			if test (count $argv) -ne 2
				echo $usage >&2
				return 2
			end
			set -l digits (string upper -- $argv[2])
			if not string match -qr '^[0-9A-F]+$' -- $digits
				echo "hexnum: not a hex number: $argv[2]" >&2
				return 2
			end
			# bc reads lowercase letters as variables, so the digits must be uppercase.
			printf '%d ' (printf 'ibase=16;%s\n' $digits | bc)
			printf '%s\n' (printf 'ibase=16;obase=2;%s\n' $digits | bc)
		case d
			if test (count $argv) -ne 2
				echo $usage >&2
				return 2
			end
			if not string match -qr '^[0-9]+$' -- $argv[2]
				echo "hexnum: not a decimal number: $argv[2]" >&2
				return 2
			end
			printf '%s ' (printf 'obase=16;%s\n' $argv[2] | bc)
			printf '%s\n' (printf 'obase=2;%s\n' $argv[2] | bc)
		case '*'
			echo $usage >&2
			return 2
	end
end
