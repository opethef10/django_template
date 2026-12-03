from django.http import HttpResponse
from django.test import RequestFactory, TestCase

from src.middleware import NoindexQueryStringMiddleware


class NoindexQueryStringMiddlewareTests(TestCase):
    def run_middleware(self, url, response=None):
        middleware = NoindexQueryStringMiddleware(lambda request: response or HttpResponse("ok"))
        return middleware(RequestFactory().get(url))

    def test_plain_url_stays_indexable(self):
        self.assertNotIn("X-Robots-Tag", self.run_middleware("/drivers/"))

    def test_query_string_url_is_noindexed(self):
        response = self.run_middleware("/drivers/?series=f1&teammate=x")
        self.assertEqual(response["X-Robots-Tag"], "noindex, follow")

    def test_view_can_opt_out(self):
        own = HttpResponse("ok")
        own["X-Robots-Tag"] = "all"
        self.assertEqual(self.run_middleware("/blog/?page=2", own)["X-Robots-Tag"], "all")

    def test_header_set_on_real_page(self):
        self.assertEqual(self.client.get("/?utm_source=test")["X-Robots-Tag"], "noindex, follow")
        self.assertNotIn("X-Robots-Tag", self.client.get("/"))
