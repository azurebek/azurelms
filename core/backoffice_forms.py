from django import forms
from django.contrib.auth import get_user_model

from core.access import teacher_course_queryset
from core.rich_content_policy import sanitize_public_editorial
from courses.models import Course, Exam, ExamSection, Lesson, Module


class CourseBackofficeForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = [
            "title",
            "description",
            "instructor",
            "level",
            "duration",
            "price",
            "cover_mode",
            "gradient_preset",
            "gradient_cover_title",
            "gradient_cover_label",
            "is_active",
            "certificate_requires_all_assignments_approved",
            "certificate_min_lesson_completion_percent",
            "certificate_min_attendance_percent",
        ]
        widgets = {
            "title": forms.TextInput(attrs={"class": "field-input", "placeholder": "Kurs nomi..."}),
            "description": forms.Textarea(attrs={"class": "field-textarea", "rows": 4}),
            "instructor": forms.Select(attrs={"class": "field-input"}),
            "level": forms.Select(attrs={"class": "field-input"}),
            "duration": forms.NumberInput(attrs={"class": "field-input", "min": 1}),
            "price": forms.NumberInput(attrs={"class": "field-input", "min": 0, "step": "1000"}),
            "cover_mode": forms.Select(attrs={"class": "field-input"}),
            "gradient_preset": forms.Select(attrs={"class": "field-input"}),
            "gradient_cover_title": forms.TextInput(attrs={"class": "field-input"}),
            "gradient_cover_label": forms.TextInput(attrs={"class": "field-input"}),
            "certificate_min_lesson_completion_percent": forms.NumberInput(
                attrs={"class": "field-input", "min": 0, "max": 100}
            ),
            "certificate_min_attendance_percent": forms.NumberInput(
                attrs={"class": "field-input", "min": 0, "max": 100}
            ),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)
        User = get_user_model()
        instructors = User.objects.filter(is_staff=True)
        if user is not None and not user.is_superuser:
            instructors = instructors.filter(pk=user.pk)
        self.fields["instructor"].queryset = instructors.order_by(
            "first_name",
            "last_name",
            "username",
        )


class LessonBackofficeForm(forms.ModelForm):
    """Dars muharririning formasi.

    `module` ro'yxati `user` bo'yicha cheklanadi (`CourseBackofficeForm` dagi
    `instructor` bilan bir xil sabab): aks holda o'qituvchi darsni begona
    kursning moduliga **ko'chirib** yuborardi va bu view'dagi tekshiruvni
    chetlab o'tardi — dars scope ichida ochiladi, keyin scope tashqarisiga
    saqlanardi. Shuning uchun scope ikki joyda ham majburlanadi.
    """

    class Meta:
        model = Lesson
        fields = ["title", "module", "video_url", "content", "order", "xp_reward"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "field-input", "id": "lessonTitle"}),
            "module": forms.Select(attrs={"class": "field-input"}),
            "video_url": forms.URLInput(attrs={"class": "field-input", "placeholder": "https://youtube.com/watch?v=..."}),
            "content": forms.Textarea(attrs={"class": "field-textarea", "rows": 8}),
            "order": forms.NumberInput(attrs={"class": "field-input", "min": 0}),
            "xp_reward": forms.NumberInput(attrs={"class": "field-input", "min": 0, "id": "lessonXp"}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)
        modules = Module.objects.select_related("course")
        if user is not None:
            modules = modules.filter(course__in=teacher_course_queryset(user))
        self.fields["module"].queryset = modules.order_by(
            "course__title",
            "order",
            "title",
        )


class ExamBackofficeForm(forms.ModelForm):
    """Imtihon muharririning formasi.

    `course` va `prerequisite_exam` ro'yxatlari `user` bo'yicha cheklanadi.
    Ikki sabab, va ikkalasi ham alohida:

    * `course` — view'dagi tekshiruvni chetlab o'tish yo'li: imtihon scope
      ichida ochilib, begona kursga **ko'chirib** saqlanardi;
    * `prerequisite_exam` — bu yerda ko'chirish xavfi yo'q (`Exam.clean()`
      prerequisite shu kurs ichida bo'lishini talab qiladi), lekin ro'yxat
      bazadagi **barcha** imtihon nomini ko'rsatardi, ya'ni begona kurs
      tarkibi ochilib qolardi.
    """

    class Meta:
        model = Exam
        labels = {
            "title": "Imtihon nomi", "course": "Kurs", "exam_type": "Imtihon turi",
            "weight_percentage": "Yakuniy bahodagi ulushi (%)",
            "passing_score": "O‘tish uchun kerakli natija (%)",
            "max_attempts": "Necha marta topshirish mumkin",
            "prerequisite_exam": "Oldin topshirilishi kerak bo‘lgan imtihon",
            "requires_all_assignments_approved": "Barcha topshiriqlar tasdiqlangan bo‘lsin",
            "minimum_lesson_completion_percent": "Darslarning kamida necha foizi tugatilgan bo‘lsin",
            "minimum_attendance_percent": "Eng kam davomat (%)",
        }
        fields = [
            "title",
            "course",
            "exam_type",
            "weight_percentage",
            "passing_score",
            "max_attempts",
            "prerequisite_exam",
            "requires_all_assignments_approved",
            "minimum_lesson_completion_percent",
            "minimum_attendance_percent",
        ]
        widgets = {
            "title": forms.TextInput(attrs={"class": "field-input"}),
            "course": forms.Select(attrs={"class": "field-input"}),
            "exam_type": forms.Select(attrs={"class": "field-input"}),
            "weight_percentage": forms.NumberInput(attrs={"class": "field-input", "min": 0, "max": 100}),
            "passing_score": forms.NumberInput(attrs={"class": "field-input", "min": 0, "max": 100}),
            "max_attempts": forms.NumberInput(attrs={"class": "field-input", "min": 1}),
            "prerequisite_exam": forms.Select(attrs={"class": "field-input"}),
            "minimum_lesson_completion_percent": forms.NumberInput(
                attrs={"class": "field-input", "min": 0, "max": 100}
            ),
            "minimum_attendance_percent": forms.NumberInput(
                attrs={"class": "field-input", "min": 0, "max": 100}
            ),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)
        courses = Course.objects.all()
        prerequisite_qs = Exam.objects.published().select_related("course")
        if user is not None:
            scope = teacher_course_queryset(user)
            courses = scope
            prerequisite_qs = prerequisite_qs.filter(course__in=scope)
        self.fields["course"].queryset = courses.order_by("title")
        prerequisite_qs = prerequisite_qs.order_by("course__title", "title")
        if self.instance and self.instance.pk:
            prerequisite_qs = prerequisite_qs.exclude(pk=self.instance.pk)
        self.fields["prerequisite_exam"].queryset = prerequisite_qs


class ExamSectionBackofficeForm(forms.ModelForm):
    class Meta:
        model = ExamSection
        labels = {
            "title": "Bo‘lim nomi", "section_type": "Bo‘lim turi",
            "instructions": "O‘quvchiga ko‘rsatma", "reading_text": "O‘qish uchun matn",
            "media_url": "Audio yoki video havolasi", "max_score": "Eng yuqori ball",
            "time_limit_minutes": "Ajratilgan vaqt (daqiqa)", "order": "Bo‘limning tartib raqami",
        }
        fields = [
            "title",
            "section_type",
            "instructions",
            "reading_text",
            "media_url",
            "max_score",
            "time_limit_minutes",
            "order",
        ]
        widgets = {
            "title": forms.TextInput(attrs={"class": "field-input"}),
            "section_type": forms.Select(attrs={"class": "field-input"}),
            "instructions": forms.Textarea(attrs={"class": "field-textarea", "rows": 5}),
            "reading_text": forms.Textarea(attrs={"class": "field-textarea", "rows": 5}),
            "media_url": forms.URLInput(attrs={"class": "field-input", "placeholder": "https://..."}),
            "max_score": forms.NumberInput(attrs={"class": "field-input", "min": 0}),
            "time_limit_minutes": forms.NumberInput(attrs={"class": "field-input", "min": 1}),
            "order": forms.NumberInput(attrs={"class": "field-input", "min": 0}),
        }

    def clean(self):
        cleaned = super().clean()
        for name in ("instructions", "reading_text"):
            if name in self.changed_data and cleaned.get(name):
                cleaned[name] = sanitize_public_editorial(cleaned[name])
        return cleaned
