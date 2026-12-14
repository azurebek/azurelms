"""Cache policy for private views, including redirects and error responses."""

from django.urls import Resolver404, resolve
from django.utils.cache import patch_vary_headers

from frontend.public_policy import CacheClass, PRIVATE, classify, surface_by_name


PRIVATE_PATH_FAMILIES = ("/users/", "/teacher/", "/backoffice/", "/bot/miniapp/")


def protect_private_response(response):
    response["Cache-Control"] = "private, no-store, max-age=0"
    response["Pragma"] = "no-cache"
    response["Referrer-Policy"] = "same-origin"
    response.headers.setdefault("X-Robots-Tag", "noindex, nofollow, noarchive")
    patch_vary_headers(response, ["Cookie"])
    response.headers.pop("ETag", None)
    response.headers.pop("Last-Modified", None)
    return response


class PrivateResponseMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        match = request.resolver_match
        if match is None:
            # CommonMiddleware redirects and some early error responses never
            # reach the view. Keep their cache policy scoped to the same path.
            try:
                match = resolve(request.path_info.rstrip("/") + "/", urlconf=getattr(request, "urlconf", None))
            except Resolver404:
                if request.path_info.startswith(PRIVATE_PATH_FAMILIES):
                    return protect_private_response(response)
        if match:
            policy = surface_by_name().get(match.view_name)
            if classify(match.view_name) == PRIVATE or (policy and policy.cache_class == CacheClass.SENSITIVE_NO_STORE):
                return protect_private_response(response)
        return response
