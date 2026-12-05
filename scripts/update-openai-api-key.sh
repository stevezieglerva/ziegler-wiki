#!/usr/bin/env bash

set -Eeuo pipefail

readonly SECRET_ID="${ZIEGLER_SECRET_ID:-ziegler-secrets-collection/openai/apikey}"
readonly AWS_PROFILE_NAME="${ZIEGLER_AWS_PROFILE:-default}"
readonly AWS_REGION_NAME="${ZIEGLER_AWS_REGION:-us-east-1}"

require_command() {
    command -v "$1" >/dev/null 2>&1 || {
        printf 'Required command not found: %s\n' "$1" >&2
        exit 1
    }
}

require_command aws
require_command jq

if [[ ! -r /dev/tty ]]; then
    printf 'This script requires an interactive terminal.\n' >&2
    exit 1
fi

secret_value=''
confirmation=''
payload_file=''

cleanup() {
    if [[ -n "$payload_file" && -f "$payload_file" ]]; then
        rm -f -- "$payload_file"
    fi
    unset secret_value confirmation payload_file
}

trap cleanup EXIT

printf 'New value for %s: ' "$SECRET_ID" >&2
IFS= read -r -s secret_value </dev/tty
printf '\n' >&2

if [[ -z "$secret_value" ]]; then
    printf 'Secret value cannot be empty.\n' >&2
    exit 1
fi

printf 'Confirm new value: ' >&2
IFS= read -r -s confirmation </dev/tty
printf '\n' >&2

if [[ "$secret_value" != "$confirmation" ]]; then
    printf 'Secret values did not match. No update was made.\n' >&2
    exit 1
fi

payload_file="$(mktemp -t ziegler-secrets-input.XXXXXX)"
chmod 600 "$payload_file"

jq -cn \
    --arg secret_id "$SECRET_ID" \
    --arg secret_string "$secret_value" \
    '{SecretId: $secret_id, SecretString: $secret_string}' > "$payload_file"

version_id="$(
    aws secretsmanager put-secret-value \
        --profile "$AWS_PROFILE_NAME" \
        --region "$AWS_REGION_NAME" \
        --cli-input-json "file://$payload_file" \
        --no-cli-pager \
        --query VersionId \
        --output text
)"

printf 'Updated %s (version %s).\n' "$SECRET_ID" "$version_id"
