from django import template
from django.utils import timezone

register = template.Library()

MINUTE = 60
HOUR = MINUTE * 60
DAY = HOUR * 24


@register.filter
def model_type(instance):
    return type(instance).__name__


@register.filter
def get_posted_at_display(posted_at):
    seconds_ago = (timezone.now() - posted_at).total_seconds()
    if seconds_ago <= HOUR:
        return f'Publié il y a {int(seconds_ago) // MINUTE} minutes'
    elif seconds_ago <= DAY:
        return f'Publié il y a {int(seconds_ago) // HOUR} heures'
    return f'Publié il y a {posted_at.strftime("%d %b %y à %H:%M")}'


@register.simple_tag(takes_context=True)
def get_poster_display(context, user):
    if user == context['user']:
        return 'Vous'
    else:
        return user.username
