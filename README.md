# ShopSmart | E-commerce recommendation system

ShopSmart is a Django storefront that helps shoppers find similar products using catalog text. Open a product to see its neighbors, compare results through the JSON API, or register a demo account and follow an order through simulated checkout.

![ShopSmart catalog showing the coffee collection, category filters, prices in rupees and cart controls](docs/catalog.png)

## Try it locally

Use Python 3.13. From the repository root, create a virtual environment with `python -m venv .venv`. Activate it with `.\.venv\Scripts\Activate.ps1` on Windows or `source .venv/bin/activate` on macOS and Linux.

```sh
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py train_recommender
python manage.py runserver
```

Open [the local catalog](http://127.0.0.1:8000/) and search for **Ridge Daypack**. Its closest match in the sample catalog is **Summit Daypack**. Both descriptions mention hiking backpacks, padded straps and rain covers. You can also inspect the [local API response](http://127.0.0.1:8000/recommendations/api/recommend/?product=Ridge%20Daypack&top_n=3). Browsing and recommendations are public. Registration unlocks the cart, order history and simulated payment outcomes.

## How ranking works

1. The training command combines the name, brand, category and description for each product and fits a scikit-learn TF-IDF vectorizer.
2. It computes cosine similarity one product at a time using sparse vectors, excludes the source product and saves up to 20 matching IDs per product in a JSON index. Requests read those IDs in rank order.
3. If a product has too few indexed neighbors, the service fills remaining slots by category, brand and rating. Retrain after changing the catalog.

The included 12 products are fictional and designed to exercise related-item discovery. Ranking uses catalog content. The project has no user-preference training data or benchmark measuring shopper satisfaction.

## Verification

```sh
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

GitHub Actions tests against PostgreSQL, seeds and trains a clean catalog, checks a known recommendation, verifies production settings and audits Python dependencies. Local development uses SQLite. See the [checks workflow](.github/workflows/checks.yml).

## Deploy the demo

The [Render Blueprint](render.yaml) defines a Django web service and PostgreSQL database. In the Render dashboard, choose **New → Blueprint**, connect this repository, select the branch containing `render.yaml`, and review the resource plans before deploying. The Blueprint generates a signing key, supplies the database connection, collects static files and seeds the demo at startup. See [Render's Django guide](https://render.com/docs/deploy-django).

Once Render reports a healthy deployment, open its assigned HTTPS URL. Check the catalog and the Ridge Daypack API example above on that host. Use that verified address in the repository's **About → Website** field and as the live-demo link on your résumé or LinkedIn. The GitHub repository can be shared separately as source code.
