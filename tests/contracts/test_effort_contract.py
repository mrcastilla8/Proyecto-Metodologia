from datetime import datetime, timedelta, timezone

import pytest
from pydantic import ValidationError

from tesis_exp.contracts.models import EffortEvent


@pytest.mark.parametrize("timestamp", [datetime(2026, 11, 30), datetime(2026, 11, 30, 7, tzinfo=timezone(timedelta(hours=-5)))])
def test_effort_event_requires_timezone_and_utc(timestamp):
    with pytest.raises(ValidationError, match="UTC"):
        EffortEvent(session_id="s", event_id="e", event_type="INICIO", timestamp_utc=timestamp, actor="HUMANO", artifact_sha256="a" * 64)
