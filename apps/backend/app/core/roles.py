from enum import Enum


class UserRole(str, Enum):
    VOTER = "voter"
    ADMIN = "admin"
    AUDITOR = "auditor"
