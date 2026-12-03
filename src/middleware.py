from django.template import engines
from django.template.exceptions import TemplateDoesNotExist
from django.template.loader import render_to_string
from django.http import Http404


class MarkdownMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Check if URL ends with .md
        if request.path_info.endswith('.md'):
            # Store original path and mark as markdown
            request.original_path = request.path_info
            request.is_markdown = True
            # Strip .md for URL resolution
            request.path_info = request.path_info[:-3]
            if not request.path_info.endswith('/'):
                request.path_info += '/'
            request.path = request.path_info
        else:
            request.is_markdown = False
            request.original_path = request.path_info

        return self.get_response(request)

    def process_template_response(self, request, response):
        """Swap .html template to .md if markdown request"""
        if not getattr(request, 'is_markdown', False):
            return response

        if not hasattr(response, 'template_name'):
            return response

        template_name = response.template_name

        # Handle template lists (common with ListView/MultipleObjectTemplateResponseMixin)
        if isinstance(template_name, (list, tuple)):
            for t in template_name:
                md_template = self.get_md_template_name(t)
                if self.template_exists(md_template):
                    response.template_name = md_template
                    response['Content-Type'] = 'text/markdown; charset=utf-8'
                    self._prepend_frontmatter(request, response)
                    return response
            raise Http404(f"Markdown template not found for: {template_name}")
        else:
            # Single template
            md_template = self.get_md_template_name(template_name)
            if self.template_exists(md_template):
                response.template_name = md_template
                response['Content-Type'] = 'text/markdown; charset=utf-8'
                self._prepend_frontmatter(request, response)
            else:
                raise Http404(f"Markdown template not found: {md_template}")

        return response

    def _prepend_frontmatter(self, request, response):
        """Prepend YAML front matter to the rendered markdown response."""
        context = getattr(response, 'context_data', None) or {}
        frontmatter = render_to_string(
            'includes/frontmatter.html', context, request=request
        ).encode('utf-8')

        def prepend(rendered):
            if getattr(rendered, 'streaming', False):
                return
            rendered.content = frontmatter + rendered.content
            if 'Content-Length' in rendered:
                rendered['Content-Length'] = str(len(rendered.content))

        response.add_post_render_callback(prepend)

    def get_md_template_name(self, template_name):
        """Convert template name to .md version"""
        if template_name.endswith('.html'):
            return template_name.replace('.html', '.md')
        else:
            return template_name + '.md'

    def template_exists(self, template_name):
        """Check if template exists in any Django template engine"""
        for engine in engines.all():
            try:
                engine.get_template(template_name)
                return True
            except TemplateDoesNotExist:
                pass
        return False


class NoindexQueryStringMiddleware:
    """Ask search engines not to index URL variants with a query string.

    Filters, sorting and tracking parameters (?series=..., ?utm_source=...) create endless
    near-duplicate URLs. The plain URL, which is what the sitemap lists, stays indexable, and
    links on the page are still followed. A view that wants a query URL indexed (e.g. ?page=2)
    can set its own X-Robots-Tag header, which is left alone.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if request.GET and "X-Robots-Tag" not in response:
            response["X-Robots-Tag"] = "noindex, follow"
        return response
