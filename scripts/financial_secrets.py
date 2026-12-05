"""Runtime AWS Systems Manager Parameter Store access."""


class AwsParameterProvider:
    """Retrieve one SecureString through the AWS credentials provider chain."""

    def __init__(self, parameter_name: str, region: str = "us-east-1") -> None:
        self._parameter_name = parameter_name
        self._region = region

    def get(self) -> str:
        """Return the raw secret string without logging it."""
        import boto3

        client = boto3.client("ssm", region_name=self._region)
        response = client.get_parameter(Name=self._parameter_name, WithDecryption=True)
        value = response.get("Parameter", {}).get("Value")
        if value:
            return value
        raise RuntimeError(f"SSM parameter {self._parameter_name} has no value")
