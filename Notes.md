# Rate-limited job queue

## Approach
I started with the endpoints, then the database schema, then the Redis
and PostgreSQL containers, then Celery and the tasks. After that I added
the Procfile and Dockerfile, then tests and the README.

I began with the endpoints because they helped me establish the application's expected behaviour and understand how the different components communicated with each other before implementing the infrastructure.

The Hardest part was to implement Celery, Redis and PostgreSQl because each component has their own roles and rules and making them work together reliably required careful handling of asynchronous functions, jobs and retries as well as failures.

If I had to do it again. I would probably start by defining the architecture and data flow, then implement tests for each component independently before integrating everything. this way it would be easier to debug and identify any integration issues.

## Decision 1
I chose UUID over auto-incrementing IDs because sequential IDs are predictable, making  it easier for someone else to guess other users links. UUID generates random identifiers that are harder to guess.
The downside is UUID makes the URL longer and less readable

## Decision 2
I chose running PostgreSQL and Redis in Docker containers instead of using managed online services because i wanted a consistent and isolated environment without depending on any external services or cloud configs. Docker also makes it easier to  start, stop and manage both services locally. It also makes it easier to setup on other machines.
The downside is that i have to manage the containers manually. Unlike managed services online.

## One thing that is wrong or unfinished
One thing that is still unfinished is handling duplicate job execution safely. if a worker crashes after completing the task but before saving the result in database, the sweep mechanism can picks up the job and executes the job again. I would improve this by implementing idempotency checks, ensuring that retrying a job does not repeat the function that is already done once

## With another day
I would add an integration test that restarts a real worker in  the middle of processing a job and verify that the sweep mechanism recovers it successfully, because right now worker crash recovery has not been fully tested end to end. A job might be executed twice if the workers crashed  before saving the result in  database.