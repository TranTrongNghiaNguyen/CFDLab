from cfdlab.application.execution import ExecutionStatus


def test_execution_status():

    assert ExecutionStatus.PENDING.value == "pending"
    assert ExecutionStatus.QUEUED.value == "queued"
    assert ExecutionStatus.RUNNING.value == "running"
    assert ExecutionStatus.SUCCEEDED.value == "succeeded"
    assert ExecutionStatus.FAILED.value == "failed"
    assert ExecutionStatus.CANCELLED.value == "cancelled"