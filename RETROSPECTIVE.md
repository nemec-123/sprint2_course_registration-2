# Sprint 2 Retrospective

## What Went Well
First, the team focused on completing an end-to-end workflow instead of building disconnected pages. Connecting login, course search, registration, schedule viewing, and course withdrawal made the system easier to test from a student's perspective.

Second, database testing was performed after each major function was added. This helped the team verify that registrations were actually inserted and deleted rather than only appearing visually in the browser.

Third, the team used a shared definition of done: a feature was not considered complete until it worked through the user interface, backend route, and SQLite database.

## What Could Be Improved
Task ownership should have been assigned earlier. The team lost valuable time because development did not begin at the start of the sprint. In the next sprint, each user story should have an owner and due date before coding begins.

The team should also commit smaller changes to GitHub more frequently. Smaller commits would make code review easier and reduce the risk of losing working code.

Finally, testing should include a written checklist for every acceptance criterion. This would make it easier to confirm that no required behavior was overlooked.

## Challenges We Faced
The most significant challenge was the late start. Because the team had not completed development before the review deadline, the remaining work had to be reduced to the highest-value registration workflow.

A second challenge was persistence-layer integration. Static HTML pages were not enough for the review, so the team had to connect the interface to a backend and relational database. The team addressed this by using Flask for server-side processing and SQLite for student, course, and registration data.

A third challenge was preventing invalid registrations. Database uniqueness constraints and server-side checks were added to stop duplicate registrations and prevent registration when a course is full.

## Action Items
1. Assign one owner and one backup owner to every user story at sprint planning.
2. Set an internal feature-completion deadline at least two days before the review.
3. Require every completed feature to pass a UI, backend, and database test.
4. Use smaller GitHub commits with descriptive messages after each working change.
5. Hold a brief team checkpoint three times per week to surface blockers.
6. Record a practice demonstration before the official review.
