# Sprint Progress and Review Notes

## Project: Gig Workforce and Freelance Talent Marketplace

- Technology: Python, SQL Server and MongoDB
- Development Approach: Agile Scrum
- Total Sprints: 3
- Duration: 10 Working Days

---

## Sprint 1 – Database and Domain Model

**Duration:** Days 1–3

### Sprint Goal

Design a normalized relational database, establish the
layered project structure and implement the domain model.

### Tasks Completed

- [x] S1-O1: Establish project folder structure.
- [x] S1-O2: Design the ER diagram and entity relationships.
- [x] S1-O3: Create SQL schema with keys and constraints.
- [x] S1-O4: Insert sample data and implement R1–R3 reports.
- [x] S1-O5: Implement all nine Python entity classes.

### Daily Stand-up

| Day | Work Completed |
|-----|----------------|
| 1 | Requirement analysis, database design and relationships |
| 2 | SQL tables, constraints, sample data and report queries |
| 3 | Entity classes and layered project structure |

### Sprint Review

- Designed nine relational tables following normalization principles.
- Implemented primary keys, foreign keys and junction tables.
- Created sample records and SQL report queries.
- Implemented entity classes with constructors, getters and setters.

### Sprint Retrospective

- Keep: Normalized database design and modular structure.
- Improve: Maintain documentation alongside development.

---

## Sprint 2 – Data Access and Business Logic

**Duration:** Days 4–7

### Sprint Goal

Establish database connectivity and implement all functional
requirements, business rules and activity logging.

### Tasks Completed

- [x] S2-O1: Implement SQL Server and MongoDB connectivity.
- [x] S2-O2: Create the abstract service interface.
- [x] S2-O3: Implement custom exception classes.
- [x] S2-O4: Implement FR1–FR5 and BR1–BR4.
- [x] S2-O5: Review code and transaction management.
- [x] Implement skill matching and best-five recommendations.
- [x] Implement tiered commission and payment calculations.
- [x] Implement MongoDB activity logging and aggregation.

### Daily Stand-up

| Day | Work Completed |
|-----|----------------|
| 4 | Configuration reader and database connectivity |
| 5 | Registration, skill management and job posting |
| 6 | Proposals, skill matching and contract lifecycle |
| 7 | Commission, reviews, reports and MongoDB logging |

### Sprint Review

- Implemented database-backed marketplace operations.
- Enforced business rules using custom exceptions and constraints.
- Implemented parameterized SQL queries.
- Used transactions with commit and rollback.
- Implemented MongoDB activity logging.

### Code Review

- Methods follow snake_case naming conventions.
- Classes follow PascalCase naming conventions.
- SQL queries use parameterized inputs.
- Monetary calculations use Decimal.
- SQL cursors are closed after database operations.
- Common validation and transaction logic is reusable.

### Sprint Retrospective

- Keep: Reusable service methods and transaction management.
- Improve: Expand validation and edge-case testing.

---

## Sprint 3 – Application, Testing and Delivery

**Duration:** Days 8–10

### Sprint Goal

Complete the console application, implement automated
testing and prepare the project for final submission.

### Tasks Completed

- [x] S3-O1: Implement the menu-driven MainModule.
- [x] S3-O2: Implement input validation and exception handling.
- [x] S3-O3: Write 22 automated test cases.
- [x] S3-O4: Prepare README and project documentation.
- [x] S3-O5: Prepare the final application demonstration.
- [x] Implement separate test databases.
- [x] Integrate all marketplace operations and reports.

### Daily Stand-up

| Day | Work Completed |
|-----|----------------|
| 8 | Console menu and input validation |
| 9 | Automated testing and error-handling verification |
| 10 | Documentation and final demonstration preparation |

### Sprint Review

- Implemented 20 menu options covering marketplace operations,
  reporting and activity logging.
- Created 22 automated tests covering business rules,
  calculations, lifecycle transitions and exceptions.
- Integrated SQL Server and MongoDB into the console application.
- Prepared project documentation and demonstration scenarios.

### Sprint Retrospective

- Keep: Layered architecture and incremental development.
- Improve: Extend automated testing and resource management.

---

## Final Project Summary

The project implements a console-based freelance marketplace
using Python, SQL Server and MongoDB.

Key deliverables include:

- Nine relational database tables.
- Nine Python entity classes.
- Five functional requirements.
- Four business rules.
- Three analytical reports.
- Skill-based freelancer recommendations.
- Tiered commission and payment management.
- MongoDB activity logging.
- Twenty menu options.
- Twenty-two automated test cases.

The application follows object-oriented programming principles,
layered architecture and sprint-based incremental development.
