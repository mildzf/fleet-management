# Scoped permissions

Django Groups define permission bundles. RoleAssignment grants a bundle globally, by branch, by department, or by their intersection. Multiple active grants combine by union. Expired, revoked, future and inactive-unit grants do not confer access. A user's home branch and department are descriptive, not grants.

Use has_scoped_permission for object and proposed create/update scope checks, and filter_scoped_queryset for list visibility. ScopedObjectPermission is an opt-in DRF adapter; views must supply method permissions and object scope. Never use Django's unscoped has_perm for business authorization. Built-in admin remains superuser-only for these models. No business endpoints are added in this phase.

Role grants are retained and revoked rather than deleted. Group permission edits affect all current grants immediately. Full audit event logging, operational policy hierarchy (requires Vehicle), employee transfer history, default role bundles and domain-specific permissions remain future work. Company logo upload is disabled pending protected media. 
