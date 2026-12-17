from django import forms
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET

from .services.recommender import recommend_by_name


class RecommendationForm(forms.Form):
    product = forms.CharField(label="Product name", max_length=255)
    top_n = forms.IntegerField(label="Number of results", min_value=1, max_value=20, initial=5)


def recommend_view(request):
    form = RecommendationForm()
    results = []
    if request.method == "POST":
        form = RecommendationForm({
            "product": request.POST.get("product", request.POST.get("product_name")),
            "top_n": request.POST.get("top_n", 5),
        })
        if form.is_valid():
            results = recommend_by_name(form.cleaned_data["product"], form.cleaned_data["top_n"])
    return render(request, "main.html", {"form": form, "recommendations": results})


@require_GET
def recommend_api(request):
    form = RecommendationForm({"product": request.GET.get("product"), "top_n": request.GET.get("top_n", 5)})
    if not form.is_valid():
        return JsonResponse({"error": form.errors}, status=400)
    name = form.cleaned_data["product"]
    results = recommend_by_name(name, form.cleaned_data["top_n"])
    fields = ("id", "name", "brand", "category", "rating", "image_url")
    return JsonResponse({"query": name, "count": len(results), "results": [
        {field: getattr(product, field) for field in fields} for product in results
    ]})
