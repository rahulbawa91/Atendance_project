from django import template
from django.utils.safestring import mark_safe

register = template.Library()


@register.filter
def get_item(dictionary, key):
    """Get an item from a dictionary"""
    if dictionary is None:
        return None
    return dictionary.get(key)


@register.filter
def percentage(value, total):
    """Calculate percentage"""
    if not total or total == 0:
        return 0
    try:
        return round((float(value) / float(total)) * 100, 2)
    except (ValueError, ZeroDivisionError):
        return 0


@register.filter
def status_badge(status):
    """Return Bootstrap badge HTML for attendance status"""
    badges = {
        'P': '<span class="badge bg-success">Present</span>',
        'A': '<span class="badge bg-danger">Absent</span>',
        'L': '<span class="badge bg-warning text-dark">Late</span>',
        'E': '<span class="badge bg-info">Excused</span>',
    }
    return mark_safe(badges.get(status, '<span class="badge bg-secondary">Unknown</span>'))


@register.filter
def status_color(status):
    """Return color class for status"""
    colors = {
        'P': 'success',
        'A': 'danger',
        'L': 'warning',
        'E': 'info',
    }
    return colors.get(status, 'secondary')


@register.simple_tag
def attendance_stats(records):
    """Calculate attendance statistics"""
    total = records.count()
    present = records.filter(status='P').count()
    absent = records.filter(status='A').count()
    late = records.filter(status='L').count()
    excused = records.filter(status='E').count()
    
    return {
        'total': total,
        'present': present,
        'absent': absent,
        'late': late,
        'excused': excused,
        'percentage': round((present / total * 100), 2) if total > 0 else 0
    }


@register.filter
def multiply(value, arg):
    """Multiply the value by the arg"""
    try:
        return float(value) * float(arg)
    except (ValueError, TypeError):
        return 0


@register.filter
def subtract(value, arg):
    """Subtract the arg from the value"""
    try:
        return float(value) - float(arg)
    except (ValueError, TypeError):
        return 0