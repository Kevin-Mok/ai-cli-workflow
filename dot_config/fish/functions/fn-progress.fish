function fn-progress
    set -l plain_index (contains -i -- --plain $argv)
    if test -n "$plain_index"
        set -e argv[$plain_index]
        set -fx CLI_PLAIN 1
    end
    argparse 'k/kills=' -- $argv
    or return $status

    set -lx TZ America/Toronto
    set -l season_start "2026-12-05"
    set -l season_last_day "2027-03-03"
    set -l level_goal 120

    set -l start_seconds (date -d "$season_start 00:00:00" +%s)
    set -l end_seconds (date -d "$season_last_day +1 day" +%s)
    set -l current_seconds (date +%s)
    set -l last_day (date -d "$season_last_day" '+%B %-d, %Y')

    if test "$current_seconds" -lt "$start_seconds"
        cli-message 📅 "Fortnite Infinite Season 1 starts on "(date -d "$season_start" '+%B %-d, %Y')" (Toronto)."
        return
    end

    if test "$current_seconds" -ge "$end_seconds"
        cli-message 📅 "Fortnite Infinite Season 1 ended on $last_day (Toronto)."
        return
    end

    set -l duration (math "$end_seconds - $start_seconds")
    set -l elapsed (math "$current_seconds - $start_seconds")
    set -l remaining_days (math -s0 "($end_seconds - $current_seconds) / 86400")
    set -l progress (math -s0 "round($elapsed * 100 / $duration)")
    set -l time_left "$remaining_days days left"
    switch "$remaining_days"
        case 0
            set time_left "Less than a day left"
        case 1
            set time_left "1 day left"
    end

    cli-message 📅 "Fortnite Infinite Season 1"
    printf '   %s. Ends %s (Toronto). %s%% complete.\n' "$time_left" "$last_day" "$progress"

    if set -q argv[1]
        set -l level $argv[1]
        echo
        cli-message 🎮 "Level $level of $level_goal"
        if test "$level" -ge "$level_goal"
            printf '   Goal reached.\n'
        else
            set -l pace_days (math -s0 "($level * $duration / $level_goal - $elapsed) / 86400")
            if test "$pace_days" -eq 0
                printf '   On pace.\n'
            else
                set -l distance (math "abs($pace_days)")
                set -l unit days
                if test "$distance" -eq 1
                    set unit day
                end
                set -l position 'ahead of'
                if test "$pace_days" -lt 0
                    set position behind
                end
                printf '   %s %s %s pace.\n' "$distance" "$unit" "$position"
            end

            if test "$elapsed" -gt 0
                set -l daily_average (math -s2 "$level * 86400 / $elapsed")
                printf '   Averaging %s levels/day.' "$daily_average"
                if test "$level" -gt 0
                    set -l days_to_goal (math -s0 "($level_goal - $level) * $elapsed / $level / 86400")
                    switch "$days_to_goal"
                        case 0
                            printf ' Less than a day to goal.'
                        case 1
                            printf ' About a day to goal.'
                        case '*'
                            printf ' About %s days to goal.' "$days_to_goal"
                    end
                end
                echo
            end
        end
    end

    if set -q _flag_kills
        echo
        fn-budget --kills="$_flag_kills" --summary
        or return $status
    end
end
