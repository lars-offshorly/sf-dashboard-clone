# mypy: ignore-errors
"""
WTForms Select Widget Patch

Patches the default Select widget to handle 3-tuple choices (value, label, selected)
instead of the expected 4-tuple format (value, label, selected, render_kw).
"""
from wtforms.widgets.core import html_params
from wtforms.widgets import Select
from markupsafe import Markup


def patched_select_call(self, field, **kwargs):
    kwargs.setdefault("id", field.id)
    if self.multiple:
        kwargs["multiple"] = True
    flags = getattr(field, "flags", {})
    for k in dir(flags):
        if k in self.validation_attrs and k not in kwargs:
            kwargs[k] = getattr(flags, k)
    select_params = html_params(name=field.name, **kwargs)
    html = [f"<select {select_params}>"]
    if field.has_groups():
        for group, choices in field.iter_groups():
            optgroup_params = html_params(label=group)
            html.append(f"<optgroup {optgroup_params}>")
            for choice in choices:
                val, label, selected, render_kw = choice
                html.append(self.render_option(val, label, selected, **render_kw))
            html.append("</optgroup>")
    else:
        for choice in field.iter_choices():
            val, label, selected = choice
            render_kw = {}
            html.append(self.render_option(val, label, selected, **render_kw))
    html.append("</select>")
    return Markup("".join(html))


Select.__call__ = patched_select_call
