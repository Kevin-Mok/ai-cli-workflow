function kvv --description 'Restart Vesktop'
	killall vesktop 2>/dev/null
	vesktop $argv
end
