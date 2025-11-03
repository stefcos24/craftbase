from enum import Enum

class UserRole(str, Enum):
    CUSTOMER = "customer"
    CONTRACTOR = "contractor"
    ADMIN = "admin"