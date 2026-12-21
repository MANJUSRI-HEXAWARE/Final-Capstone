# Gig Workforce and Freelance Talent Marketplace

## Project Overview

Gig Workforce is a console-based freelance marketplace developed
using Python, SQL Server and MongoDB as part of the Hexaware
Final Capstone Project.

The application connects clients with freelancers and manages
the complete workflow from job posting and skill-based matching
to contract completion, payment and reviews.

## Technology Stack

- Python 3.13
- Microsoft SQL Server – Relational database
- MongoDB – Activity logging
- pyodbc and pymongo – Database connectivity
- unittest – Automated testing
- Git and GitHub – Version control
- Agile Scrum – Project development

## Agile Development

| Sprint | Implementation |
|--------|----------------|
| Sprint 1 | Database design, SQL scripts and entity classes |
| Sprint 2 | Database connectivity, business logic and exception handling |
| Sprint 3 | Console application, testing and final delivery |

## Key Functionalities

- Client and freelancer registration
- Job posting and skill management
- Proposal submission and freelancer ranking
- Contract lifecycle management
- Tiered commission and payment calculation
- Review and rating management
- Business reports and MongoDB activity logging

## Project Architecture

The application follows a layered architecture consisting of:

- **Entity:** Domain models and encapsulation.
- **DAO:** Database operations and business logic.
- **Utility:** Database connectivity and configuration.
- **Exception:** Custom exception handling.
- **Main:** Menu-driven application and input validation.
- **Tests:** Automated functionality verification.

## Database Design

SQL Server maintains nine relational tables with primary keys,
foreign keys, junction tables and integrity constraints.

MongoDB maintains activity logs for successful business operations,
including timestamps, record IDs and operation details.

## Business Rules

- Only one proposal can be accepted per job.
- A freelancer can submit only one proposal per job.
- Reviews are allowed only once after contract completion.
- Commission is calculated based on previous lifetime earnings.

## Reports

- R1 – Top freelancers by earnings and rating.
- R2 – Job fill rate.
- R3 – Skill demand versus supply.

## Setup

1. Create and activate the Python virtual environment.
2. Install dependencies using `pip install -r requirements.txt`.
3. Execute `sql/schema.sql` and `sql/sample_data.sql` in SSMS.
4. Configure SQL Server and MongoDB in `db.properties`.
5. Start the MongoDB service.

## Execution

```powershell
python -m main.check_connection
python -m main.demo_sprint2
python -m main.main_module
```

## Testing

The project includes 22 automated test cases covering business
rules, calculations, lifecycle transitions and exception handling.

```powershell
python -m unittest -v tests.test_marketplace
```

## Assumptions

- All monetary values are in INR.
- Commission rates are 20%, 15% and 10%, based on earnings tiers.
- Skill matching is calculated using the percentage of matched
  required skills.
- Contract lifecycle: Offered → Active → Completed or Cancelled.
- Payment details are maintained in the contract table.

## AI Assistance

AI tools were used for planning, development, debugging
and documentation.

## Author

Manju Sri V  
Hexaware – Final Capstone Project
