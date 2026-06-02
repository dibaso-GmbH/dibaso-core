# General TODOs
- workflow versioning
- auto restart workflows after crash
- code cleanup:
   - remove direct SQL usage from other modules except scheduler.py
   - refactor init db SQL scripts and migrations to enable for easy embedding in another application
   - database transaction
- task execution refactoring
- real world testing, bugfixing

**Estimate: 3 weeks**

# Versioning

Validate and store YAML definition in DB (maybe serialize as JSON to store in native Postgres JSON) when starting the execution of a workflow.

When resuming a workflow, load definition from DB.

# Auto restart

After a system crash, workflows previously in execution should be resumed automatically.

## Migration

How to migrate a workflow from V1 to V2?

# Code cleanup

## Consolidate SQL usage

Consolidate all SQL into scheduler.py. Use SQLAlchemy instead of direct asyncpg usage

## API cleanup

The execution loop:

```
materialize_tasks(...)

while True
    tasks = claim_tasks(...)
    for task in tasks:3
        mark_started(task)
        executor = get_executor(task)
        executor.execute(task)
        ...

```

should be put into its own method. The client code shouldn't be concerned how the workflow is executed.

## Refactor DB scripts

To make it easy to use it as a library in another application:

infra/postgres/initdb/01_base.sql must be refactored into a migration.

# Task execution

Currently all tasks execute on the default async loop. To be more scalable and have finer control, the execution model should be changed to be able to use multiple workers.

The workflow should act as an orchestrator that decides when to dispatch tasks. THe workflow can be run in the same process as the client app or in a separate process to have more isolation of the async loop.

The workers should run in different processes and pull tasks from queues and execute them. Using queues allows controlling the concurrency and the rate of execution. The queues can be implemented either in Postgres or using some external queueing mechanism (Redis, Zeromq, etc).

# Alternatives

## Conductor OSS

- workflow defined in JSON. It can be defined programmatically in Python but is stored as JSON in the DB.
- the state of the workflow execution is tracked in the DB
- workflow definitions supports:
    - switch (if-else, switch-case)
    - loops
    - fork/join
    - ...
- predefined system tasks:
    - http - make http request
    - llm_chat - make calls to LLMs
    - human - human-in-the-loop
    - ...
- workflow definition (orchestration) and task implementation are decoupled. The Conductor server executes the workflow while the workers talk to the server via the API and execute the tasks.
- native support for human in the loop
- retry policy for tasks
- supports restarting workflow from start or from step
- global concurrency limit for tasks
- supports versioning workflows
- flexible deployment but requires at minimum a container for the Conductor server (API, engine, etc) and a PostgreSQL DB. The workflow runs inside the server, the PythonSDK makes calls to the server API.
- REST and GRPC API
- large community

Example:
```json
{
  "name": "document_change_approval_workflow",
  "description": "Workflow to handle document change approvals and conditional ingestion or deletion.",
  "version": 1,
  "inputParameters": [
    "change_type"
  ],
  "outputParameters": {
    "approval_status": "${human_approval_task.output.status}",
    "approval_comment": "${human_approval_task.output.comment}",
    "execution_result": "${SWITCH_change_type.output.evaluationResult}"
  },
  "schemaVersion": 2,
  "restartable": true,
  "workflowStatusListenerEnabled": false,
  "tasks": [
    {
      "name": "human_approval_task",
      "taskReferenceName": "human_approval_task",
      "type": "HUMAN",
      "inputParameters": {
        "change_type": "${workflow.input.change_type}"
      },
      "optional": false
    },
    {
      "name": "SWITCH_change_type",
      "taskReferenceName": "SWITCH_change_type",
      "type": "SWITCH",
      "expression": "switchCase",
      "evaluatorType": "value-param",
      "inputParameters": {
        "switchCase": "${workflow.input.change_type}"
      },
      "decisionCases": {
        "DELETE": [
          {
            "name": "delete_document_task",
            "taskReferenceName": "delete_document_task",
            "type": "SIMPLE",
            "inputParameters": {
              "comment": "${human_approval_task.output.comment}"
            }
          }
        ]
      },
      "defaultCase": [
        {
          "name": "ingest_document_task",
          "taskReferenceName": "ingest_document_task",
          "type": "SIMPLE",
          "inputParameters": {
            "comment": "${human_approval_task.output.comment}"
          }
        }
      ]
    }
  ]
}
```

```python
import sys
from conductor.client.automation.worker_configuration import WorkerConfiguration
from conductor.client.http.models.task import Task
from conductor.client.http.models.task_result import TaskResult
from conductor.client.http.models.task_result_status import TaskResultStatus
from conductor.client.worker.worker import Worker
from conductor.client.task_handler import TaskHandler

# -------------------------------------------------------------------------
# 1. Human Approval Worker
# -------------------------------------------------------------------------
def human_approval_worker(task: Task) -> TaskResult:
    """
    Simulates a human approval process by prompting the user via the keyboard.
    """
    task_result = TaskResult(task_id=task.task_id, workflow_instance_id=task.workflow_instance_id)

    # Extract the change type passed from the workflow input
    change_type = task.input_data.get("change_type", "UNKNOWN")

    print("\n" + "="*40)
    print(f"[PENDING APPROVAL] Change Type: {change_type}")
    print("="*40)

    # 1. Read decision from keyboard
    decision = ""
    while decision not in ["yes", "no"]:
        decision = input("Approve this change? (Yes/No): ").strip().lower()

    # 2. Read optional comment from keyboard
    comment = input("Enter an optional comment: ").strip()

    # Prepare the output data to return to the workflow
    task_result.output_data = {
        "status": "APPROVED" if decision == "yes" else "REJECTED",
        "comment": comment if comment else "No comment provided."
    }

    # Fail the task in the workflow if the user chose 'No'
    if decision == "no":
        print("❌ Change rejected by user.")
        task_result.status = TaskResultStatus.FAILED
    else:
        print("✅ Change approved by user.")
        task_result.status = TaskResultStatus.COMPLETED

    return task_result

# -------------------------------------------------------------------------
# 2. Delete Task Worker (Stub)
# -------------------------------------------------------------------------
def delete_document_worker(task: Task) -> TaskResult:
    """
    Stub worker to handle asset deletion logic.
    """
    task_result = TaskResult(task_id=task.task_id, workflow_instance_id=task.workflow_instance_id)
    comment = task.input_data.get("comment", "")

    print(f"\n[EXECUTE] Running Delete Task... (Approval Comment: '{comment}')")
    print("...Deleting document from database and storage stubs...")

    task_result.output_data = {"result": "Document successfully deleted"}
    task_result.status = TaskResultStatus.COMPLETED
    return task_result

# -------------------------------------------------------------------------
# 3. Ingest Task Worker (Stub)
# -------------------------------------------------------------------------
def ingest_document_worker(task: Task) -> TaskResult:
    """
    Stub worker to handle asset ingestion logic.
    """
    task_result = TaskResult(task_id=task.task_id, workflow_instance_id=task.workflow_instance_id)
    comment = task.input_data.get("comment", "")

    print(f"\n[EXECUTE] Running Ingest Task... (Approval Comment: '{comment}')")
    print("...Parsing document data and writing to database stubs...")

    task_result.output_data = {"result": "Document successfully ingested"}
    task_result.status = TaskResultStatus.COMPLETED
    return task_result


# -------------------------------------------------------------------------
# Main Execution / Registration Block
# -------------------------------------------------------------------------
def main():
    # Update the URL to point to your running Conductor OSS instance API layout
    # (By default Conductor OSS uses http://localhost:8080/api)
    config = WorkerConfiguration(server_api_url="http://localhost:8080/api")

    # Bind the python functions to the Conductor Task Names
    workers = [
        Worker(
            task_definition_name="human_approval_task",
            execute_function=human_approval_worker,
            configuration=config
        ),
        Worker(
            task_definition_name="delete_document_task",
            execute_function=delete_document_worker,
            configuration=config
        ),
        Worker(
            task_definition_name="ingest_document_task",
            execute_function=ingest_document_worker,
            configuration=config
        )
    ]

    print("Starting Conductor Python workers. Polling for tasks... (Press Ctrl+C to exit)")

    # Start polling the server for work
    handler = TaskHandler(workers=workers, configuration=config)
    handler.start_processes()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nWorkers stopped.")
        sys.exit(0)
```

## DBOS

It's already used in enterprise-core for the ingestion workflow.

- workflow defined as Python code. Therefore the usual Python constructs like conditions, loops, etc are supported. The workflow definition is not persisted to the DB
- the state of the workflow execution is tracked in the DB
- the workflow definition and the tasks implementations are more tightly coupled. Tasks (called "steps") are implemented as decorated Python functions. The workflow calls the steps via queues, hence the execution of the workflow and of the tasks are decoupled.
- supports human-in-the-loop via send/receive durable events
- global concurrency limit for tasks via queues
- supports versioning workflows
- no REST API out of the box
- can be used in embedded mode as a library. Requires only a PostgresSQL DB.
- small community

Example - [ingestion_workflow.py](https://github.com/dibaso-GmbH/enterprise-core/blob/main/components/enterprise_core/ingestion/workflows/ingestion_workflow.py)
