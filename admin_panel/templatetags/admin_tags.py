from django import template

register = template.Library()


@register.filter
def get_item(obj, attr_name):
    """获取对象属性"""
    try:
        return getattr(obj, attr_name, '')
    except:
        return ''


@register.filter
def get_field_display(obj, field_name):
    """获取字段的显示值"""
    try:
        method_name = f'get_{field_name}_display'
        if hasattr(obj, method_name):
            return getattr(obj, method_name)()
        return getattr(obj, field_name, '')
    except:
        return ''














