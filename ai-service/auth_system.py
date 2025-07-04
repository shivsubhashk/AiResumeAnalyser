"""
Authentication and User Management System for AI Resume Optimizer
Handles user registration, login, JWT tokens, and plan management (paid/unpaid)
"""

import jwt
import bcrypt
import json
import os
from datetime import datetime, timedelta
from typing import Dict, Optional, List
from dataclasses import dataclass, asdict
from enum import Enum
import uuid

class UserPlan(Enum):
    """User subscription plans"""
    FREE = "free"
    PAID = "paid"

@dataclass
class User:
    """User data model"""
    id: str
    email: str
    password_hash: str
    plan: UserPlan
    created_at: str
    last_login: str
    usage_count: int
    max_requests_per_month: int
    is_active: bool = True
    
    def to_dict(self) -> Dict:
        """Convert user to dictionary for JSON serialization"""
        user_dict = asdict(self)
        user_dict['plan'] = self.plan.value
        user_dict['password_hash'] = ""  # Don't expose password hash
        return user_dict

class AuthManager:
    """Manages user authentication and authorization"""
    
    def __init__(self, secret_key: str = None, users_file: str = "users.json"):
        self.secret_key = secret_key or os.getenv("JWT_SECRET_KEY", "your-secret-key-change-in-production")
        self.users_file = users_file
        self.users: Dict[str, User] = {}
        self.load_users()
    
    def load_users(self):
        """Load users from JSON file"""
        try:
            if os.path.exists(self.users_file):
                with open(self.users_file, 'r') as f:
                    data = json.load(f)
                    for user_data in data:
                        user = User(
                            id=user_data['id'],
                            email=user_data['email'],
                            password_hash=user_data['password_hash'],
                            plan=UserPlan(user_data['plan']),
                            created_at=user_data['created_at'],
                            last_login=user_data['last_login'],
                            usage_count=user_data['usage_count'],
                            max_requests_per_month=user_data['max_requests_per_month'],
                            is_active=user_data.get('is_active', True)
                        )
                        self.users[user.id] = user
        except Exception as e:
            print(f"Error loading users: {e}")
            self.users = {}
    
    def save_users(self):
        """Save users to JSON file"""
        try:
            users_data = []
            for user in self.users.values():
                user_dict = asdict(user)
                user_dict['plan'] = user.plan.value
                users_data.append(user_dict)
            
            with open(self.users_file, 'w') as f:
                json.dump(users_data, f, indent=2)
        except Exception as e:
            print(f"Error saving users: {e}")
    
    def register_user(self, email: str, password: str, plan: UserPlan = UserPlan.FREE) -> Dict:
        """Register a new user"""
        # Check if email already exists
        for user in self.users.values():
            if user.email.lower() == email.lower():
                return {"success": False, "error": "Email already registered"}
        
        # Create new user
        user_id = str(uuid.uuid4())
        password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        now = datetime.now().isoformat()
        
        # Set limits based on plan
        max_requests = 10 if plan == UserPlan.FREE else 1000
        
        user = User(
            id=user_id,
            email=email.lower(),
            password_hash=password_hash,
            plan=plan,
            created_at=now,
            last_login=now,
            usage_count=0,
            max_requests_per_month=max_requests
        )
        
        self.users[user_id] = user
        self.save_users()
        
        # Generate JWT token
        token = self.generate_token(user_id)
        
        return {
            "success": True,
            "user": user.to_dict(),
            "token": token,
            "message": f"User registered successfully with {plan.value} plan"
        }
    
    def login_user(self, email: str, password: str) -> Dict:
        """Authenticate user and return JWT token"""
        # Find user by email
        user = None
        for u in self.users.values():
            if u.email.lower() == email.lower():
                user = u
                break
        
        if not user:
            return {"success": False, "error": "Invalid email or password"}
        
        if not user.is_active:
            return {"success": False, "error": "Account is deactivated"}
        
        # Verify password
        if not bcrypt.checkpw(password.encode('utf-8'), user.password_hash.encode('utf-8')):
            return {"success": False, "error": "Invalid email or password"}
        
        # Update last login
        user.last_login = datetime.now().isoformat()
        self.save_users()
        
        # Generate JWT token
        token = self.generate_token(user.id)
        
        return {
            "success": True,
            "user": user.to_dict(),
            "token": token,
            "message": "Login successful"
        }
    
    def verify_token(self, token: str) -> Optional[User]:
        """Verify JWT token and return user"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=["HS256"])
            user_id = payload.get("user_id")
            if user_id and user_id in self.users:
                user = self.users[user_id]
                if user.is_active:
                    return user
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None
        return None
    
    def generate_token(self, user_id: str, expires_in: int = 24 * 60 * 60) -> str:
        """Generate JWT token for user"""
        payload = {
            "user_id": user_id,
            "exp": datetime.utcnow() + timedelta(seconds=expires_in),
            "iat": datetime.utcnow()
        }
        return jwt.encode(payload, self.secret_key, algorithm="HS256")
    
    def get_user_by_id(self, user_id: str) -> Optional[User]:
        """Get user by ID"""
        return self.users.get(user_id)
    
    def update_user_plan(self, user_id: str, new_plan: UserPlan) -> Dict:
        """Update user's subscription plan"""
        if user_id not in self.users:
            return {"success": False, "error": "User not found"}
        
        user = self.users[user_id]
        user.plan = new_plan
        user.max_requests_per_month = 1000 if new_plan == UserPlan.PAID else 10
        self.save_users()
        
        return {
            "success": True,
            "user": user.to_dict(),
            "message": f"Plan updated to {new_plan.value}"
        }
    
    def increment_usage(self, user_id: str) -> Dict:
        """Increment user's usage count"""
        if user_id not in self.users:
            return {"success": False, "error": "User not found"}
        
        user = self.users[user_id]
        user.usage_count += 1
        
        # Check if user has exceeded their limit
        if user.usage_count > user.max_requests_per_month:
            self.save_users()
            return {
                "success": False,
                "error": f"Usage limit exceeded. {user.plan.value} plan allows {user.max_requests_per_month} requests per month.",
                "current_usage": user.usage_count,
                "limit": user.max_requests_per_month
            }
        
        self.save_users()
        return {
            "success": True,
            "current_usage": user.usage_count,
            "limit": user.max_requests_per_month,
            "remaining": user.max_requests_per_month - user.usage_count
        }
    
    def reset_monthly_usage(self):
        """Reset usage counts for all users (call this monthly)"""
        for user in self.users.values():
            user.usage_count = 0
        self.save_users()
    
    def get_user_stats(self, user_id: str) -> Dict:
        """Get user statistics"""
        if user_id not in self.users:
            return {"success": False, "error": "User not found"}
        
        user = self.users[user_id]
        return {
            "success": True,
            "stats": {
                "plan": user.plan.value,
                "current_usage": user.usage_count,
                "monthly_limit": user.max_requests_per_month,
                "remaining_requests": user.max_requests_per_month - user.usage_count,
                "created_at": user.created_at,
                "last_login": user.last_login
            }
        }
    
    def list_users(self, admin_user_id: Optional[str] = None) -> List[Dict]:
        """List all users (admin only)"""
        # In production, verify admin privileges
        return [user.to_dict() for user in self.users.values()]

# Global auth manager instance
auth_manager = AuthManager()

def get_auth_manager() -> AuthManager:
    """Get the global auth manager instance"""
    return auth_manager 