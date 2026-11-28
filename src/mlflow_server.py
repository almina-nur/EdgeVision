"""Start the tracking service with the Compose database configuration."""

import os

from src.database_config import database_url


def main():
    url = database_url().render_as_string(hide_password=False)
    os.execvp(
        "mlflow",
        [
            "mlflow", "server",
            "--host", "0.0.0.0", "--port", "5000",
            "--backend-store-uri", url,
            "--artifacts-destination", "/mlflow/artifacts",
        ],
    )


if __name__ == "__main__":
    main()
