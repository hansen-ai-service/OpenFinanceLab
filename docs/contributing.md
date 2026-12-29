# Contribution & Workflow Guidelines

Thank you for your contributions to the project! Because this repository is **public**, potential employers may review your code, commit history, and issue discussions. Please follow these guidelines to keep our workflow organized and professional.

## 📋 Picking & Managing Issues

* **Self-Assign Issues:** Claim issues by assigning yourself to them. Every issue—including collaborative ones—must have one primary **Owner** responsible for seeing it through.
* **Move to "In Progress":** Once you start working on an issue, move its card to **In Progress** on the Kanban board.
* **Collaborate Freely:** Choose issues based on your interests and skills. If an issue you want is already claimed, feel free to ask the owner if you can collaborate on it.
* **Handle Blocked Prerequisites:** If all available issues have unfinished prerequisites, pick one anyway and do as much work as you can assuming the prerequisites are complete. We will adjust and integrate the work once the dependencies are ready.
* **Pace Yourself:** This is a large project, and more contributors will join later. Issues have been intentionally broken down into smaller tasks so you can ship faster and see steady progress.
* **Ask for Help:** If you get stuck on a problem after trying to solve it on your own for a while, reach out to the team. We all move faster when we help each other out.

---

## 🌿 Branch & Commit Conventions

* **Never Push Directly to `main`:** Always create a new branch for your work so `main` stays stable and deployable.
* **Use Descriptive Branch Names:** Name your branch using a prefix that describes the work, followed by the issue number and a short slug:
  * `feat/12-add-login-form` (new features)
  * `fix/15-header-alignment` (bug fixes)
  * `docs/18-update-readme` (documentation)
* **Write Clear Commit Messages:** Keep commits focused on a single logical change and write brief, descriptive messages in the imperative mood (e.g., *"Add user authentication endpoint"* rather than *"Fixed stuff"*).
* **Stay Synced with `main`:** Pull the latest changes from `main` into your feature branch regularly to avoid large merge conflicts later.
* **Include Documentation:** Every issue requires documentation of some kind (code comments, docstrings, or updated Markdown files). Check the issue's deliverable requirements before finishing.

---

## 🔄 Pull Requests (PRs) & Code Reviews

Every issue generally requires a Pull Request (PR) and an approval before merging.

1. **Open a PR & Request a Review:** When your work is ready, open a PR, link it to the relevant issue (e.g., `Resolves #12`), and request a reviewer. We should take turns reviewing each other's PRs.
   * *Note on Collaborative Issues:* Issues tagged **`collaborative`** require at least one reviewer who did not work on the issue (unless the entire team participated).
2. **Update the Kanban Board:** Move the issue card to **In Review**.
3. **Address Feedback:**
   * If the reviewer requests changes and you agree, make the updates and push them to your branch.
   * If you disagree with a suggestion, discuss it in the PR comments until you reach an agreement.
4. **Merge & Close:** Once approved, merge the PR, delete your merged feature branch to keep the repository tidy, move the issue to **Done** on the Kanban board, and pick your next issue!
