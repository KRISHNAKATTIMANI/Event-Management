"""
Register admin account directly through Firebase
"""
import requests
import json

# Load Firebase config
with open('firebase_config.json', 'r') as f:
    config = json.load(f)

FIREBASE_WEB_API_KEY = config['firebase_web_api_key']

def register_admin(email, password, name):
    """Register admin account in Firebase"""
    url = f"https://identitytoolkit.googleapis.com/v1/accounts:signUp?key={FIREBASE_WEB_API_KEY}"
    
    payload = {
        "email": email,
        "password": password,
        "returnSecureToken": True
    }
    
    try:
        response = requests.post(url, json=payload)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Admin account registered successfully!")
            print(f"   Email: {email}")
            print(f"   Password: {password}")
            print(f"   Firebase UID: {data.get('localId')}")
            print(f"\nYou can now login with these credentials and will have admin access.")
            return True
        else:
            error_data = response.json()
            error_message = error_data.get('error', {}).get('message', 'Unknown error')
            
            if 'EMAIL_EXISTS' in error_message:
                print(f"ℹ️  Account already exists with email: {email}")
                print(f"   The existing account is already configured as admin.")
                print(f"   If you forgot the password, use the 'Forgot Password' link on the login page.")
                return False
            else:
                print(f"❌ Registration failed: {error_message}")
                return False
                
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

if __name__ == '__main__':
    admin_email = 'krishnakattimanimb@gmail.com'
    admin_password = '123321'
    admin_name = 'Krishna Kattimani'
    
    print("Registering admin account...")
    print(f"Email: {admin_email}")
    print(f"Password: {admin_password}\n")
    
    register_admin(admin_email, admin_password, admin_name)
