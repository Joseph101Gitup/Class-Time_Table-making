from django import template

register = template.Library()


@register.filter
def get_item(dictionary, key):
    """Access a dict item by key in templates."""
    if isinstance(dictionary, dict):
        return dictionary.get(key)
    return None


@register.filter
def get_nested(outer_dict, key):
    """Access the outer dict by a model instance key (using pk)."""
    if isinstance(outer_dict, dict):
        # Try direct key first, then by pk
        if key in outer_dict:
            return outer_dict[key]
        try:
            return outer_dict.get(key)
        except Exception:
            return None
    return None
