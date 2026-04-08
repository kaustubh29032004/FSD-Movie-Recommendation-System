import bcrypt
import streamlit as st
from utils.database import Database
from typing import Optional, Dict

class Auth:
    def __init__(self):
        self.db = Database()
    
    def hash_password(self, password: str) -> str:
        """Hash password using bcrypt"""
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    def verify_password(self, password: str, hashed: str) -> bool:
        """Verify password against hash"""
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
    
    def register_user(self, username: str, email: str, password: str) -> tuple[bool, str]:
        """Register new user"""
        if len(username) < 3:
            return False, "Username must be at least 3 characters"
        if len(password) < 6:
            return False, "Password must be at least 6 characters"
        if '@' not in email:
            return False, "Invalid email format"
        
        password_hash = self.hash_password(password)
        success = self.db.add_user(username, email, password_hash)
        
        if success:
            return True, "Registration successful"
        else:
            return False, "Username or email already exists"
    
    def login_user(self, username_or_email: str, password: str) -> tuple[bool, Optional[Dict], str]:
        """Login user with username or email and return user data if successful"""
        user = self.db.get_user_by_username_or_email(username_or_email)
        if user and self.verify_password(password, user['password_hash']):
            # Set session state with persistence
            st.session_state.logged_in = True
            st.session_state.user = user
            st.session_state.user_id = user['id']
            return True, user, "Login successful"
        else:
            return False, None, "Invalid username/email or password"
    
    def logout_user(self):
        """Clear session state"""
        st.session_state.logged_in = False
        st.session_state.user = None
        st.session_state.user_id = None
        if 'selected_movie' in st.session_state:
            del st.session_state.selected_movie
    
    def is_authenticated(self) -> bool:
        """Check if user is logged in"""
        return st.session_state.get('logged_in', False) and st.session_state.get('user') is not None
    
    def get_current_user(self) -> Optional[Dict]:
        """Get current logged in user"""
        return st.session_state.get('user', None)
    
    def require_auth(self):
        """Decorator-like function to require authentication"""
        if not self.is_authenticated():
            st.warning("Please log in to access this page")
            if st.button("Go to Login"):
                st.switch_page("Movie_Recommendation_System.py")
            st.stop()
        return self.get_current_user()