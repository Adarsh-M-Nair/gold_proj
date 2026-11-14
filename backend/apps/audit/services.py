from .models import AuditLog


def record_event(request, action, resource_type, resource_id="", metadata=None):
    user = getattr(request, "user", None)
    actor = user if user is not None and user.is_authenticated else None
    return AuditLog.objects.create(
        actor=actor,
        action=action,
        resource_type=resource_type,
        resource_id=str(resource_id)[:100],
        ip_address=request.META.get("REMOTE_ADDR"),
        metadata=metadata or {},
    )