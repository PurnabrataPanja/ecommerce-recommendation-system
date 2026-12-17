# Repository Guidelines

## Project structure

Django settings and routes live in `config/`. Put feature changes in their owning app: `products/` for discovery, `recommendations/` for ranking, `accounts/` for authentication, and `cart/` or `orders/` for checkout. Shared HTML lives in `templates/`. Keep tests in the app’s `tests.py` and migrations in its `migrations/` directory.

## Development and data

Use Python 3.13 and install `requirements.txt` in a virtual environment. Run these commands from the repository root:

- `python manage.py migrate` applies schema changes.
- `python manage.py seed_demo` adds missing fictional products and preserves existing catalog entries.
- `python manage.py train_recommender` regenerates the JSON neighbor index. Retrain after catalog changes.
- `python manage.py runserver` starts the local SQLite demo.

The optional TSV preparation script requires `requirements-data.txt`. Use `load_products` for a CSV import. Replacing an existing catalog requires `--replace` and deletes its cart entries. Use a disposable database or take a backup first.

## Style and testing

Use four spaces, `snake_case` functions, `PascalCase` classes and `Decimal` currency values. Name tests `test_<behavior>` and exercise the public route or management command. Cover ranking order, empty catalogs, ownership and checkout retries when changing those behaviors.

Run `python manage.py test` and `python manage.py makemigrations --check --dry-run` before pushing. Commit model migrations with the change that requires them. CI also runs the suite against PostgreSQL, audits dependencies and checks the production configuration.

## Security and releases

Review authentication, ownership, CSRF, input validation and dependency changes at each milestone. Use POST for writes. Keep credentials, databases, private datasets and generated index files out of Git. The public demo uses simulated payments and accepts no card details.

Make one focused commit per verified milestone, using an imperative subject such as `fix(cart): enforce quantity limits`. Open a feature-branch PR with the behavior change, test results, migration or deployment notes and screenshots for visible changes. Update the README when setup or demo behavior changes. Verify a hosted URL before advertising it, and support portfolio performance claims with reproducible measurements.
