#!/usr/bin/env bash

set -Eeuo pipefail

readonly PARAMETER_NAME="${ZIEGLER_PARAMETER_NAME:-/ziegler-secrets-collection/openai/apikey}"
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

printf 'New value for %s: ' "$PARAMETER_NAME" >&2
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

payload_file="$(mktemp -t ziegler-parameter-input.XXXXXX)"
chmod 600 "$payload_file"

jq -cn \
    --arg parameter_name "$PARAMETER_NAME" \
    --arg parameter_value "$secret_value" \
    '{Name: $parameter_name, Value: $parameter_value, Type: "SecureString", Overwrite: true}' > "$payload_file"

version_id="$(
    aws ssm put-parameter \
        --profile "$AWS_PROFILE_NAME" \
        --region "$AWS_REGION_NAME" \
        --cli-input-json "file://$payload_file" \
        --no-cli-pager \
        --query Version \
        --output text
)"

printf 'Updated %s (version %s).\n' "$PARAMETER_NAME" "$version_id"
