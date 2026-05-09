class AgencyController:
    def __init__(self):
        # Mock IAM / RBAC roles
        self.user_roles = {
            "dev-service-account-04": ["developer", "basic_rag"],
            "admin-user-01": ["admin", "full_rag"],
            "unauthorized-user": ["guest"]
        }

    def resolve_identity(self, user_identity: str) -> list:
        return self.user_roles.get(user_identity, ["guest"])

    def minimize_context(self, user_identity: str, context: list) -> list:
        roles = self.resolve_identity(user_identity)
        minimized = []
        for chunk in context:
            req_role = chunk.get("required_role", "guest")
            if req_role == "guest" or req_role in roles or "admin" in roles:
                minimized.append(chunk)
        return minimized

    def validate_action(self, user_identity: str, action: str) -> bool:
        roles = self.resolve_identity(user_identity)
        if "admin" in roles:
            return True
        if "developer" in roles and action.startswith("read_"):
            return True
        return False
