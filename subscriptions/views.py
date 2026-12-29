from django.views.generic import ListView
from .models import Plan
from .catalog import purchase_plans
from frontend.public_content import DOCUMENT_RENDERERS, home_courses
from frontend.public_v1 import PublicFrontendV1Mixin

class PricingView(PublicFrontendV1Mixin, ListView):
    model = Plan
    template_name = 'subscriptions/pricing.html'
    context_object_name = 'plans'
    
    def get_queryset(self):
        # Using prefetch_related reduces database queries
        return purchase_plans().prefetch_related('features')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['active_nav'] = 'pricing'
        if self.public_renderer in DOCUMENT_RENDERERS:
            # PUBLIC-02 / PE4: davr kurs taklifidagi bilan bir manbadan; narx kursga bog'liqligini kurslar bandi ko'rsatadi.
            from courses.public_offer import billing_period_days

            context['period_days'] = billing_period_days()
            context['pricing_courses'] = home_courses()
        return context
