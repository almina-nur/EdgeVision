import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock, patch

from src.experiment_tracking import log_experiment


class ExperimentTrackingTest(TestCase):
    def test_optional_tracking_does_not_load_client(self):
        with patch.dict(os.environ, {"MLFLOW_TRACKING_URI": ""}):
            self.assertIsNone(log_experiment("example", {}, {}))

    def test_logs_metrics_parameters_and_existing_artifacts(self):
        client = Mock()
        client.get_experiment_by_name.return_value = SimpleNamespace(experiment_id="1")
        client.create_run.return_value = SimpleNamespace(info=SimpleNamespace(run_id="2"))
        with TemporaryDirectory() as directory:
            artifact = Path(directory) / "results.csv"
            artifact.write_text("metric\n1\n", encoding="utf-8")
            with patch.dict(os.environ, {"MLFLOW_TRACKING_URI": "http://localhost:5000"}):
                tracking = SimpleNamespace(MlflowClient=Mock(return_value=client))
                with patch.dict(sys.modules, {"mlflow.tracking": tracking}):
                    log_experiment("example", {"runs": 1}, {"loss": 0.9, "nan": float("nan")}, [artifact])
        client.log_metric.assert_called_once_with("2", "loss", 0.9)
        client.log_param.assert_called_once_with("2", "runs", 1)
        client.log_artifact.assert_called_once_with("2", str(artifact))
        client.set_terminated.assert_called_once_with("2", status="FINISHED")
