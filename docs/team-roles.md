# Team Roles and Responsibilities

## Purpose and Flexibility

The roles below are proposed starting points for organizing the team's work. They are not fixed assignments, exclusive areas of ownership, or permanent titles. They may be adjusted as the project develops, as participants' interests and strengths become clearer, and as team needs and priorities change.

A proposed role is intended to provide a general area of ongoing responsibility and help the team coordinate its work. It should not prevent anyone from contributing outside that area, collaborating with others, or taking on different tasks.

**A role describes ongoing responsibility; a GitHub issue describes a specific deliverable.** The issues listed for each participant are recommendations for where they might initially contribute, not a complete definition of their role or a restriction on what they may work on.

The recommended issues are intended as a longer-term allocation plan, not a list of assignments that everyone should begin simultaneously.  Some issues depend on work that has not yet been completed, and assignments may change as the project develops.

For example, Sophie's responsibility for frontend/backend integration doesn't mean every integration-related issue must automatically be assigned to her.  Some tasks may be better handled by Rushiil or another participant.

## Proposed Roles

| Participant | Proposed role | Primary focus | Recommended GitHub issues |
|---|---|---|---|
| **Sophie Harman** | Full-Stack Engineering and Application Integration | Building and integrating application components across the frontend and backend; supporting database design, dashboard implementation, testing, AI integration, and development/deployment foundations. | OFL-008 — Compare technical approaches; OFL-038 — Design database schema *(collaborator)*; OFL-039 — Create database tables; OFL-044 — Transaction-summary endpoint; OFL-051 — Display summary metrics; OFL-060 — Automated test execution; OFL-065 — Refactor a component; OFL-066 — Fix a defect; OFL-067 — Document a design decision; OFL-068 — Local setup documentation; OFL-078 — Compare no-cost model options; OFL-079 — Model-provider interface; OFL-087 — Document AI limitations; OFL-088 — Clean setup verification. |
| **Ivan Eskic** | Data Engineering and Data Quality | Developing data-ingestion and transformation processes; generating and parsing data; detecting and handling data-quality problems; and storing validated financial records. | OFL-009 — Define transaction schema *(collaborator)*; OFL-011 — Generate synthetic revenue records; OFL-012 — Generate synthetic expense records *(collaborator)*; OFL-014 — Generate duplicate records; OFL-018 — CSV parsing; OFL-020 — Validate dates and amounts; OFL-021 — Detect duplicates; OFL-022 — Normalize transaction categories; OFL-025 — Cleaning pipeline; OFL-026 — Track ingestion counts; OFL-027 — Measure ingestion duration; OFL-029 — Test ingestion pipeline; OFL-040 — Store validated transactions; OFL-041 — Prevent invalid stored records. |
| **Astha K C** | Financial Analytics and Reporting | Defining financial reporting requirements and calculations; validating financial metrics; shaping dashboard and report content; and ensuring that outputs are consistent and useful. | OFL-005 — Define financial reporting questions; OFL-007 — Define initial data fields *(collaborator)*; OFL-016 — Generate inconsistent categories *(collaborator)*; OFL-017 — Document synthetic-data assumptions; OFL-024 — Define data-cleaning behavior *(collaborator)*; OFL-030 — Define monthly revenue calculation; OFL-032 — Define monthly expense calculation; OFL-034 — Define net cash-flow calculation; OFL-036 — Define monthly grouping rules; OFL-049 — Sketch dashboard layout; OFL-056 — Verify dashboard calculations; OFL-071 — Define report contents; OFL-074 — Test report consistency; OFL-085 — Evaluate answer correctness *(collaborator)*; OFL-094 — Identify next technical priorities *(collaborator)*. |
| **Rushiil Nakka** | Backend/API Engineering and AI Integration | Designing and implementing backend interfaces, API validation and error handling, integration between services, and the backend capabilities needed to support AI tools. | OFL-013 — Add dates and seasonal variation; OFL-043 — Define API response format; OFL-045 — Monthly-metrics endpoint; OFL-046 — API input validation; OFL-047 — Standardize API errors; OFL-061 — Continuous integration *(collaborator)*; OFL-076 — Define approved tool functions; OFL-077 — Define AI evaluation dataset *(collaborator)*; OFL-080 — Implement one analytical tool call; OFL-081 — Validate AI tool inputs; OFL-082 — Return calculated results to assistant; OFL-086 — Test model and tool failures. |
| **Su Man** | Frontend Development and Software Quality/Testing | Developing and refining frontend application components, particularly dashboard interfaces; supporting responsive UI implementation, API integration, functional testing, and quality assurance. Also developing experience with backend systems, databases, and AI integration. | OFL-042 — Test database round trips; OFL-048 — Document API examples; OFL-049 — Sketch dashboard layout; OFL-050 — Dashboard shell; OFL-052 — Display a monthly financial chart; OFL-053 — Loading and error states; OFL-054 — Display ingestion quality results; OFL-055 — Add a date-range filter; OFL-057 — Improve dashboard readability; OFL-058 — Test complete user workflow; OFL-059 — Add a focused unit test; OFL-062 — Formatting and lint checks; OFL-063 — Review a pull request; OFL-064 — Resolve a merge conflict; OFL-069 — Trace a defect to its root cause; OFL-083 — Implement a minimal question interface; OFL-089 — Run the full regression suite; OFL-090 — Verify the primary user scenario. |
| **Samantha Huang** | Financial and Business Analytics | Supporting the definition, analysis, validation, and presentation of financial and business data; contributing to data preparation, reporting, dashboard design, and selected AI-assisted analytics. Applying her marketing analytics, business analytics, and Python experience to practical data-analysis problems. | OFL-015 — Generate missing and malformed values; OFL-023 — Report rejected records; OFL-031 — Implement monthly revenue calculation; OFL-033 — Implement monthly expense calculation; OFL-035 — Implement net cash-flow calculation; OFL-037 — Implement monthly grouping; OFL-072 — Implement report-data generation; OFL-073 — Export a CSV summary; OFL-075 — Identify useful AI questions; OFL-084 — Handle unsupported questions; OFL-085 — Evaluate answer correctness *(collaborator)*. |

## Areas of Collaboration

Some work naturally crosses the proposed role boundaries. Participants should coordinate rather than treat the table as a set of separate silos. Examples include:

- **Database and data structures:** Sophie, Ivan, and Astha may work together on schema design, data fields, database implementation, and how financial information is represented.
- **Data requirements and quality:** Ivan and Astha may coordinate on the structure, assumptions, validation, and interpretation of financial data. Samantha may contribute to the analysis and communication of data-quality results.
- **Financial calculations and reporting:** Astha and Samantha may coordinate on the definitions, implementation, interpretation, and validation of financial metrics and reports.
- **Backend and frontend integration:** Sophie, Su, and Rushiil may coordinate API contracts and the integration of application components.
- **AI integration:** Sophie and Rushiil may coordinate model-provider integration, tool interfaces, backend implementation, and failure handling. Samantha may contribute to defining useful financial questions and evaluating the assistant's answers.
- **Dashboard design and reporting:** Su and Sophie may coordinate frontend implementation, while Astha and Samantha contribute financial and business perspectives on how information should be presented.
- **Testing and reliability:** Everyone is expected to test their work and help identify problems that affect the larger application. Su may take a leading role in coordinating broader testing activities.

These examples are not an exhaustive assignment of collaboration.  The appropriate participants will depend on the specific issue and the state of the project.

## Shared Expectations

Regardless of proposed role, each participant is expected to:

- Take responsibility for understanding and progressing the GitHub issues they undertake.
- Communicate progress, questions, blockers, and changes that may affect other work.
- Coordinate with teammates when tasks have dependencies or overlapping responsibilities.
- Follow the repository's contribution workflow, including branches, pull requests, and code review.
- Aim for code and documentation that are understandable, maintainable, and appropriately tested.
- Document important technical decisions and relevant assumptions.
- Be willing to review teammates' work and contribute outside their proposed area when useful.

For issues involving collaborative work, participants should coordinate their contributions and make sure individual responsibilities are clear.  When an issue is completed collaboratively, contributors should identify their respective work in the pull request or other project documentation.

Some issues are intended to be completed individually by each participant rather than assigned to one person for the entire team.  In particular, OFL-070 (Explain an individual technical contribution) and OFL-093 (Summarize an individual contribution) should be completed separately by each participant, with each person documenting their own work and evidence of contribution.

## Assignment and Prerequisite Considerations

The recommended issues above are subject to the prerequisites listed in the corresponding GitHub issues.  An issue should not be started until its prerequisites have been completed or the project lead has explicitly determined that parallel work is appropriate.

Some recommended assignments are therefore future opportunities rather than immediate tasks.  For example:

- Data-ingestion work such as OFL-020, OFL-022, OFL-023, and OFL-024 depends on the completion of earlier parsing and validation work.
- Financial calculation implementation depends on the corresponding calculation definitions being completed and reviewed.
- Database constraints and testing depend on the database implementation and transaction-storage work.
- Dashboard enhancements depend on the API and frontend foundations being available.
- AI integration work depends on the monthly-metrics endpoint and the preceding AI design and interface tasks.

The recommended issue lists should be revisited as contributors complete work, develop new interests, or become unavailable.  They are intended to help identify appropriate next contributions, not to reserve issues permanently or prevent other participants from taking them on.
