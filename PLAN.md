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

## DBOS

It's already used in enterprise-core for the ingestion workflow.

- workflow defined as Python code. Therefore the usual Python constructs like conditions, loops, etc are supported. The workflow definition is not persisted to the DB
- the state of the workflow execution is tracked in the DB
- the workflow definition and the tasks implementations are more tightly coupled. Tasks (called "steps") are implemented as decorated Python functions. The workflow calls the steps via queues, hence the execution of the workflow and of the tasks are decoupled. T
- supports human-in-the-loop via send/receive durable events
- global concurrency limit for tasks via queues
- supports versioning workflows
- no REST API out of the box
- can be used in embedded mode as a library. Requires only a PostgresSQL DB.
- small community
