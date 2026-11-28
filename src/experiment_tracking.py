"""Record successful training and benchmark runs when MLflow is configured."""

import math
import os
from collections.abc import Mapping, Sequence
from numbers import Real
from pathlib import Path


def log_experiment(
    name: str,
    parameters: Mapping[str, object],
    metrics: Mapping[str, object],
    artifacts: Sequence[str | Path] = (),
) -> None:
    uri = os.getenv("MLFLOW_TRACKING_URI")
    if not uri:
        return

    from mlflow.tracking import MlflowClient

    client = MlflowClient(tracking_uri=uri)
    experiment_name = os.getenv("MLFLOW_EXPERIMENT_NAME", "EdgeVision")
    experiment = client.get_experiment_by_name(experiment_name)
    experiment_id = (
        experiment.experiment_id if experiment else client.create_experiment(experiment_name)
    )
    run_id = client.create_run(experiment_id, run_name=name).info.run_id
    try:
        for key, value in parameters.items():
            client.log_param(run_id, key, value)
        for key, value in metrics.items():
            if isinstance(value, Real) and not isinstance(value, bool) and math.isfinite(float(value)):
                client.log_metric(run_id, key, float(value))
        for artifact in artifacts:
            if Path(artifact).is_file():
                client.log_artifact(run_id, str(artifact))
    except Exception:
        client.set_terminated(run_id, status="FAILED")
        raise
    else:
        client.set_terminated(run_id, status="FINISHED")
