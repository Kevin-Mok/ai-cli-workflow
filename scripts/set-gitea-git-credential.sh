#!/usr/bin/env bash
# Seed ~/.git-credentials for the self-hosted Gitea host used by Git LFS.
#
# Git LFS pushes over HTTPS even when the git remote uses SSH, so plain `git
# push` asks for a username on the Gitea host. The scoped `store` helper in
# dot_gitconfig.tmpl reads the credential written here.
#
# Usage: set-gitea-git-credential.sh [--help] [--dry-run] [--no-verify]
#        [--host HOST] [--user USER] [--tea-config PATH] [--cred-file PATH]
#
# Exit codes: 0 success (or dry run), 1 runtime failure, 2 usage error.

set -euo pipefail

host=git.kevin-mok.com
user=Kevin-Mok
tea_config=${TEA_CONFIG:-$HOME/.config/tea/config.yml}
cred_file=${CRED_FILE:-$HOME/.git-credentials}
dry_run=0
verify=1

usage() {
	sed -n '2,12p' "$0" | sed 's/^# \{0,1\}//'
}

die() {
	printf '%s\n' "$*" >&2
	exit 2
}

while [ "$#" -gt 0 ]; do
	case $1 in
	--help | -h)
		usage
		exit 0
		;;
	--dry-run)
		dry_run=1
		;;
	--no-verify)
		verify=0
		;;
	--host | --user | --tea-config | --cred-file)
		[ "$#" -ge 2 ] || die "missing value for $1"
		case $1 in
		--host) host=$2 ;;
		--user) user=$2 ;;
		--tea-config) tea_config=$2 ;;
		--cred-file) cred_file=$2 ;;
		esac
		shift
		;;
	*)
		die "unknown argument: $1 (try --help)"
		;;
	esac
	shift
done

command -v curl >/dev/null 2>&1 || die "curl not found"
[ -r "$tea_config" ] || die "tea config not readable: $tea_config"

token=$(awk '/^ *token:/{print $2; exit}' "$tea_config")
[ -n "$token" ] || die "no token in $tea_config (run: tea login add)"
token_len=${#token}
[ "$token_len" -ge 20 ] || die "token in $tea_config looks too short ($token_len chars)"

if [ "$verify" -eq 1 ]; then
	status=$(curl -sS -m 15 -o /dev/null -w '%{http_code}' \
		-H "Authorization: token $token" "https://$host/api/v1/user")
	[ "$status" = 200 ] || die "token rejected by https://$host/api/v1/user (HTTP $status)"
	printf 'token verified against %s\n' "$host"
fi

line="https://$user:$token@$host"

if [ "$dry_run" -eq 1 ]; then
	printf 'would write 1 credential line for %s to %s\n' "$host" "$cred_file"
	exit 0
fi

tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
if [ -f "$cred_file" ]; then
	grep -v --fixed-strings "@$host" "$cred_file" >"$tmp" || true
fi
printf '%s\n' "$line" >>"$tmp"
install -m 600 "$tmp" "$cred_file"
printf 'wrote credential for %s to %s (mode 600)\n' "$host" "$cred_file"
printf 'next: git config --global credential.https://%s.helper store\n' "$host"
