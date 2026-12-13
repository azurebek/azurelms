from django import forms
from django.utils import timezone

from .models import BlogComment, BlogPost, BlogTag


class BlogPostForm(forms.ModelForm):
    edit_revision = forms.IntegerField(min_value=0, required=False, widget=forms.HiddenInput)
    tag_names = forms.CharField(
        required=False,
        help_text="Mavzularni vergul bilan ajrating. Masalan: grammatika, turk tili, maslahat.",
        widget=forms.TextInput(
            attrs={
                "class": "tag-real-input",
                "placeholder": "grammatika, turk tili, maslahat",
            }
        ),
    )

    class Meta:
        model = BlogPost
        fields = [
            "title",
            "cover_image",
            "cover_alt_text",
            "excerpt",
            "featured_quote",
            "body",
            "tag_names",
            "featured",
            "allow_comments",
            "status",
            "published_at",
            "seo_title",
            "meta_description",
        ]
        widgets = {
            "title": forms.TextInput(attrs={"class": "title-input", "placeholder": "Maqola sarlavhasi..."}),
            "cover_image": forms.ClearableFileInput(attrs={"class": "d-none", "id": "coverFile"}),
            "cover_alt_text": forms.TextInput(attrs={"class": "seo-input", "placeholder": "Rasmda nima tasvirlangan?"}),
            "excerpt": forms.Textarea(
                attrs={"class": "subtitle-input", "rows": 2, "placeholder": "Maqola haqida qisqacha yozing..."}
            ),
            "featured_quote": forms.TextInput(
                attrs={"class": "seo-input", "placeholder": "Maqoladan muhim jumla yoki iqtibos"}
            ),
            "published_at": forms.DateTimeInput(attrs={"class": "schedule-input", "type": "datetime-local"}),
            "seo_title": forms.TextInput(attrs={"class": "seo-input", "placeholder": "Qidiruv natijasida ko‘rinadigan sarlavha"}),
            "meta_description": forms.Textarea(
                attrs={"class": "seo-input", "rows": 3, "placeholder": "Havola ulashilganda ko‘rinadigan qisqa tavsif"}
            ),
            "featured": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "allow_comments": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "status": forms.Select(attrs={"class": "panel-select"}),
        }

    def __init__(self, *args, simple_copy=False, **kwargs):
        super().__init__(*args, **kwargs)
        if simple_copy:
            placeholders = {
                "cover_alt_text": "Rasmda nima tasvirlangan?",
                "excerpt": "Maqola haqida qisqacha yozing...",
                "featured_quote": "Maqoladan muhim jumla yoki iqtibos",
                "tag_names": "grammatika, turk tili, maslahat",
                "seo_title": "Qidiruv natijasida ko‘rinadigan sarlavha",
                "meta_description": "Havola ulashilganda ko‘rinadigan qisqa tavsif",
            }
            for name, placeholder in placeholders.items():
                self.fields[name].widget.attrs["placeholder"] = placeholder
        if self.instance.pk:
            self.fields["edit_revision"].required = True
            self.initial["edit_revision"] = self.instance.edit_revision
            tags = (self.instance.working_draft["tag_names"] if self.instance.working_draft
                    else self.instance.tags.values_list("name", flat=True))
            self.fields["tag_names"].initial = ", ".join(tags)
            if self.instance.published_at:
                self.initial["published_at"] = timezone.localtime(self.instance.published_at).strftime("%Y-%m-%dT%H:%M")

    def _save_m2m(self):
        super()._save_m2m()
        tags = [BlogTag.objects.get_or_create(name=name)[0] for name in self.cleaned_tag_names()]
        self.instance.tags.set(tags)

    def cleaned_tag_names(self):
        raw_tags = self.cleaned_data.get("tag_names", "")
        names = []
        for item in raw_tags.split(","):
            name = item.strip()
            if name and name.lower() not in {existing.lower() for existing in names}:
                names.append(name)

        return sorted(names)


class BlogCommentForm(forms.ModelForm):
    class Meta:
        model = BlogComment
        fields = ["content"]
        widgets = {
            "content": forms.Textarea(
                attrs={
                    "class": "comment-textarea blog-comment-input",
                    "rows": 4,
                    "placeholder": "Fikringizni yozing...",
                    "maxlength": 2000,
                }
            )
        }
