#!/usr/bin/env bash

set -Eeuo pipefail

readonly SECRET_NAME="${ZIEGLER_SECRET_NAME:-ziegler-secrets-collection/openai/apikey}"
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

secret_file=''
payload_file=''

cleanup() {
    [[ -z "$secret_file" || ! -f "$secret_file" ]] || rm -f -- "$secret_file"
    [[ -z "$payload_file" || ! -f "$payload_file" ]] || rm -f -- "$payload_file"
    unset secret_file payload_file
}

trap cleanup EXIT

secret_file="$(mktemp -t ziegler-openai-secret.XXXXXX)"
payload_file="$(mktemp -t ziegler-parameter-input.XXXXXX)"
chmod 600 "$secret_file" "$payload_file"

aws secretsmanager get-secret-value \
    --profile "$AWS_PROFILE_NAME" \
    --region "$AWS_REGION_NAME" \
    --secret-id "$SECRET_NAME" \
    --query SecretString \
    --output text \
    --no-cli-pager > "$secret_file"

if [[ ! -s "$secret_file" ]] || grep -q '^PLACEHOLDER' "$secret_file"; then
    printf 'Source secret is empty or still a placeholder. No update was made.\n' >&2
    exit 1
fi

jq -cn \
    --arg parameter_name "$PARAMETER_NAME" \
    --rawfile parameter_value "$secret_file" \
    '{Name: $parameter_name, Value: ($parameter_value | rtrimstr("\n")), Type: "SecureString", Overwrite: true}' \
    > "$payload_file"

version_id="$(
    aws ssm put-parameter \
        --profile "$AWS_PROFILE_NAME" \
        --region "$AWS_REGION_NAME" \
        --cli-input-json "file://$payload_file" \
        --no-cli-pager \
        --query Version \
        --output text
)"

printf 'Synced Secrets Manager %s to SSM %s (version %s).\n' \
    "$SECRET_NAME" "$PARAMETER_NAME" "$version_id"
