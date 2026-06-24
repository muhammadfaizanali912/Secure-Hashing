# Contributing to Secure-Hashing

Thank you for your interest in contributing to the **Secure-Hashing** project!

## Branching Strategy

To keep our repository clean and organized, please follow these branching guidelines:
- **`main`**: The default branch. It contains production-ready code. Direct commits to `main` should be avoided when possible.
- **`development`**: The main working branch for integrating new features or addressing bugs before they are merged to `main`.
- **`feature/<name-of-feature>`**: Use this prefix for adding new features (e.g., `feature/add-argon2-improvements`).
- **`bugfix/<name-of-bug>`**: Use this prefix for addressing bugs.

## How to Collaborate

### Inviting Classmates 
If you are an admin and need to add your team:
1. Go to the repository on GitHub.
2. Click **Settings** > **Collaborators**.
3. Under "Manage Access", click **Add people**.
4. Search for your teammate's GitHub username and invite them.
5. **Recommended Permissions**: Give teammates **Write** access so they can push feature branches and create Pull Requests.

### Making Changes
1. Create your feature branch from the `development` (or `main`) branch.
2. Make your necessary changes.
3. Push your branch to GitHub.
4. Create a Pull Request (PR) on GitHub.
5. Request a review from at least one teammate before merging.

## Security Warning
**DO NOT** push `.env` files, `.db` files, or any secret keys. These have been purposefully included in the `.gitignore` to prevent leaks.
